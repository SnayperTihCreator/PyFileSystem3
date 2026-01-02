import zipfile
from datetime import datetime
from pathlib import PurePosixPath
from typing import BinaryIO

from .base import ModernFS
from .errors import ResourceNotFound, ResourceReadOnly, FileExpected
from .info import Info
from .enums import ResourceType


class ModernZipFS(ModernFS):
    def __init__(
            self,
            file: str | BinaryIO,
            write: bool = False,
            compression: int = zipfile.ZIP_DEFLATED
    ):
        super().__init__()
        self._file = file
        self._write_mode = write
        self._compression = compression
        
        if not write:
            self._zip = zipfile.ZipFile(file, "r")
            self._index = {
                str(PurePosixPath(n)): n
                for n in self._zip.namelist()
            }
            self._directory_cache = self._build_directory_cache()
        else:
            from .memoryfs import ModernMemoryFS
            self._temp_fs = ModernMemoryFS()
    
    def _build_directory_cache(self) -> set[str]:
        dirs = {"."}
        for path_str in self._index:
            dirs.update(str(p) for p in PurePosixPath(path_str).parents)
        return dirs
    
    def get_info(self, path: str) -> Info:
        if self._write_mode:
            return self._temp_fs.get_info(path)
        
        p = PurePosixPath(path)
        p_str = p.as_posix()
        if p_str in self._directory_cache:
            return Info(
                name=p.name,
                type=ResourceType.DIRECTORY,
                size=0,
                modified=None
            )
        
        # 2. Обработка файлов
        if p_str in self._index:
            zinfo = self._zip.getinfo(self._index[p_str])
            mod_time = datetime(*zinfo.date_time)
            
            return Info(
                name=p.name,
                type=ResourceType.FILE,
                size=zinfo.file_size,
                modified=mod_time,
                metadata={
                    "compress_type": zinfo.compress_type,
                    "comment": zinfo.comment
                }
            )
        
        raise ResourceNotFound(path=path)
    
    def list_dir(self, path: str) -> list[str]:
        self.get_info(path)
        
        if self._write_mode:
            return self._temp_fs.list_dir(path)
        
        p_str = str(PurePosixPath(path))
        contents = set()
        
        for entry in self._index:
            entry_path = PurePosixPath(entry)
            if str(entry_path.parent) == p_str:
                contents.add(entry_path.name)
        
        for d in self._directory_cache:
            if d != "." and str(PurePosixPath(d).parent) == p_str:
                contents.add(PurePosixPath(d).name)
        
        return sorted(list(contents))
    
    def read_bytes(self, path: str) -> bytes:
        if self._write_mode:
            return self._temp_fs.read_bytes(path)
        
        p_str = str(self._wrap_path(path))
        if p_str not in self._index:
            raise ResourceNotFound(path)
        
        with self._zip.open(self._index[p_str]) as f:
            return f.read()
    
    def write_bytes(self, path: str, contents: bytes) -> None:
        if not self._write_mode:
            raise ResourceReadOnly(path)
        self._temp_fs.write_bytes(path, contents)
    
    def close(self) -> None:
        if self.is_closed:
            return
        if self._write_mode:
            with zipfile.ZipFile(self._file, "w", self._compression) as zf:
                for path in self._temp_fs.walk.files():
                    # Сохраняем без ведущего слеша, как принято в ZIP
                    arc_path = str(PurePosixPath(path)).lstrip("/")
                    zf.writestr(arc_path, self._temp_fs.read_bytes(path))
            self._temp_fs.close()
        else:
            self._zip.close()
        super().close()
    
    def make_dir(self, path: str | PurePosixPath, recreate: bool = False) -> None:
        if not self._write_mode:
            raise ResourceReadOnly(path)
        self._temp_fs.make_dir(str(path), recreate=recreate)
    
    def open(self, path: str | PurePosixPath, mode: str = "rb", **kwargs) -> BinaryIO:
        p = self._wrap_path(path)
        p_str = str(p)
        
        if self._write_mode:
            return self._temp_fs.open(p_str, mode=mode, **kwargs)

        if "w" in mode or "a" in mode or "+" in mode:
            raise ResourceReadOnly(path)
        
        if p_str not in self._index:
            raise ResourceNotFound(path)
        
        if p_str in self._directory_cache and p_str != ".":
            raise FileExpected(path)
        
        return self._zip.open(self._index[p_str])
        
    
