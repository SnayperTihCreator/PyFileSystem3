from pathlib import PurePosixPath
from typing import BinaryIO, TypeVar, Generic

from .base import ModernFS
from .info import Info

F = TypeVar("F", bound="ModernFS")


class SubFS(ModernFS, Generic[F]):
    """Файловая система, ограниченная поддиректорией родительской ФС."""
    
    def __init__(self, parent_fs: F, sub_dir: str | PurePosixPath, close_parent: bool = False):
        super().__init__()
        self._parent_fs = parent_fs
        self._sub_dir = PurePosixPath("/").joinpath(sub_dir)
        self._close_parent = close_parent
    
    def _delegate_path(self, path: str | PurePosixPath) -> PurePosixPath:
        """Пересчитывает путь SubFS в путь родителя с защитой от выхода за пределы."""
        normalized = self._normalize_path(path)
        rel_path = normalized.relative_to("/")
        final_path = (self._sub_dir / rel_path)
        if not str(final_path).startswith(str(self._sub_dir)):
            raise PermissionError(f"Attempted to access outside of SubFS: {path}")
        
        return final_path
    
    def open(self, path: str | PurePosixPath, mode: str = "rb", **kwargs) -> BinaryIO:
        return self._parent_fs.open(self._delegate_path(path), mode, **kwargs)
    
    def get_info(self, path: str | PurePosixPath) -> Info:
        info = self._parent_fs.get_info(self._delegate_path(path))
        return info
    
    def list_dir(self, path: str | PurePosixPath) -> list[str]:
        return self._parent_fs.list_dir(self._delegate_path(path))
    
    def make_dir(self, path: str | PurePosixPath, recreate: bool = False) -> None:
        self._parent_fs.make_dir(self._delegate_path(path), recreate=recreate)
    
    def close(self) -> None:
        if self._close_parent:
            self._parent_fs.close()
    
    def __repr__(self) -> str:
        return f"SubFS(parent={self._parent_fs!r}, sub_dir={self._sub_dir!r})"