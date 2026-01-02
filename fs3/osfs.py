from pathlib import Path, PurePosixPath
from typing import BinaryIO
from datetime import datetime, timezone

from .base import ModernFS
from .enums import ResourceType
from .info import Info


class ModernOSFS(ModernFS):
    """Файловая система, работающая с реальным диском через pathlib."""
    
    def __init__(self, root_path: str | Path, create: bool = False):
        super().__init__()
        p = Path(root_path).expanduser().resolve()
        
        if create:
            p.mkdir(parents=True, exist_ok=True)
        if not p.is_dir():
            raise FileNotFoundError(f"Root path does not exist: {p}")
        
        self._root_path = p
    
    def _to_sys_path(self, path: str | PurePosixPath) -> Path:
        """Безопасный маппинг виртуального пути в реальный системный."""
        virt_path = self._normalize_path(path)
        rel_path = virt_path.relative_to("/")
        sys_path = (self._root_path / rel_path).resolve()
        if not sys_path.is_relative_to(self._root_path):
            raise PermissionError(f"Access denied: path {path} is outside of root")
        
        return sys_path
    
    def get_info(self, path: str | PurePosixPath) -> Info:
        sys_path = self._to_sys_path(path)
        if not sys_path.exists():
            raise FileNotFoundError(path)
        
        st = sys_path.stat()
        is_dir = sys_path.is_dir()
        
        return Info(
            name=sys_path.name or "/",
            type=ResourceType.DIRECTORY if is_dir else ResourceType.FILE,
            size=st.st_size,
            modified=datetime.fromtimestamp(st.st_mtime, tz=timezone.utc),
            created=datetime.fromtimestamp(st.st_ctime, tz=timezone.utc)
        )
    
    def list_dir(self, path: str | PurePosixPath) -> list[str]:
        sys_path = self._to_sys_path(path)
        if not sys_path.is_dir():
            raise NotADirectoryError(path)
        return sorted([entry.name for entry in sys_path.iterdir()])
    
    def open(self, path: str | PurePosixPath, mode: str = "rb", **kwargs) -> BinaryIO:
        sys_path = self._to_sys_path(path)
        if "b" not in mode:
            mode += "b"
        return sys_path.open(mode=mode, **kwargs)
    
    def make_dir(self, path: str | PurePosixPath, recreate: bool = False) -> None:
        sys_path = self._to_sys_path(path)
        try:
            sys_path.mkdir(exist_ok=recreate)
        except FileExistsError:
            if not recreate:
                raise
    
    def remove(self, path: str | PurePosixPath) -> None:
        sys_path = self._to_sys_path(path)
        if sys_path.is_dir():
            raise IsADirectoryError(path)
        sys_path.unlink()
    
    def remove_dir(self, path: str | PurePosixPath) -> None:
        sys_path = self._to_sys_path(path)
        sys_path.rmdir()
