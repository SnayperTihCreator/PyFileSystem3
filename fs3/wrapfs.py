from typing import TypeVar, Generic, BinaryIO
from pathlib import PurePosixPath

from .base import ModernFS
from .info import Info

F = TypeVar("F", bound="ModernFS")


class WrapFS(ModernFS, Generic[F]):
    """Базовый класс для оберток ФС, полностью совместимый с ModernFS."""
    
    def __init__(self, wrap_fs: F):
        super().__init__()
        self._wrap_fs = wrap_fs
    
    def delegate_path(self, path: str | PurePosixPath) -> PurePosixPath:
        """Трансформирует путь. По умолчанию нормализует через ModernFS."""
        return self._normalize_path(path)
    
    def open(self, path: str | PurePosixPath, mode: str = "rb", **kwargs) -> BinaryIO:
        return self._wrap_fs.open(self.delegate_path(path), mode, **kwargs)
    
    def get_info(self, path: str | PurePosixPath) -> Info:
        return self._wrap_fs.get_info(self.delegate_path(path))
    
    def list_dir(self, path: str | PurePosixPath) -> list[str]:
        return self._wrap_fs.list_dir(self.delegate_path(path))
    
    def make_dir(self, path: str | PurePosixPath, recreate: bool = False) -> None:
        self._wrap_fs.make_dir(self.delegate_path(path), recreate=recreate)
    
    def close(self) -> None:
        self._wrap_fs.close()
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self._wrap_fs!r})"


class ReadOnlyFS(WrapFS[F], Generic[F]):
    """Обертка, гарантирующая неизменяемость данных."""
    
    def open(self, path: str | PurePosixPath, mode: str = "rb", **kwargs) -> BinaryIO:
        if any(m in mode for m in ("w", "a", "x", "+")):
            raise PermissionError(f"Filesystem is read-only. Cannot open {path!s} in mode {mode}")
        return super().open(path, mode, **kwargs)
    
    def make_dir(self, path: str | PurePosixPath, recreate: bool = False) -> None:
        raise PermissionError(f"Filesystem is read-only. Cannot create directory: {path!s}")