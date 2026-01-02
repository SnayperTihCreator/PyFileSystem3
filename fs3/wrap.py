from __future__ import annotations
from typing import TYPE_CHECKING, Any, BinaryIO, TypeVar, Generic

from .wrapfs import WrapFS
from .errors import ResourceReadOnly, ResourceNotFound
from .info import Info

if TYPE_CHECKING:
    from .base import ModernFS

_F = TypeVar("_F", bound="ModernFS")


def read_only(fs: _F) -> WrapReadOnly[_F]:
    """Делает файловую систему доступной только для чтения."""
    return WrapReadOnly(fs)


def cache_directory(fs: _F) -> WrapCachedDir[_F]:
    """Включает кэширование метаданных директорий."""
    return WrapCachedDir(fs)


class WrapReadOnly(WrapFS[_F], Generic[_F]):
    """
    Максимально лаконичная реализация ReadOnly.
    Вместо ручного переопределения 20 методов, мы блокируем запись на уровне open и основных команд.
    """
    
    def _block(self, path: str | None = None) -> None:
        raise ResourceReadOnly(path=path or "unknown")
    
    def write_bytes(self, path: str, contents: bytes) -> None:
        self._block(path)
    
    def make_dir(self, path: str, recreate: bool = False) -> None:
        self._block(path)
    
    def remove(self, path: str) -> None:
        self._block(path)
    
    def open(self, path: str, mode: str = "rb", **kwargs: Any) -> BinaryIO:
        if any(m in mode for m in "wax+"):
            self._block(path)
        return self._wrap_fs.open(path, mode=mode, **kwargs)
    
    def get_meta(self) -> dict[str, Any]:
        meta = self._wrap_fs.get_meta().copy()
        meta.update(read_only=True)
        return meta


class WrapCachedDir(WrapFS[_F], Generic[_F]):
    """
    Умное кэширование листинга директорий.
    Используем pathlib-подобную логику для хранения кэша.
    """
    
    def __init__(self, wrap_fs: _F) -> None:
        super().__init__(wrap_fs)
        self._cache: dict[str, list[Info]] = {}
    
    def list_dir_info(self, path: str) -> list[Info]:
        """Новый метод для получения сразу объектов Info (вместо list_dir)."""
        if path not in self._cache:
            self._cache[path] = self._wrap_fs.list_dir_info(path)
        return self._cache[path]
    
    def get_info(self, path: str) -> Info:
        from pathlib import PurePosixPath
        p = PurePosixPath(path)
        parent = p.parent.as_posix()
        if parent in self._cache:
            for info in self._cache[parent]:
                if info.name == p.name:
                    return info
            raise ResourceNotFound(path)
        
        return self._wrap_fs.get_info(path)