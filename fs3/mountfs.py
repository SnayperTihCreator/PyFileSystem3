from __future__ import annotations
from typing import BinaryIO, Any, TYPE_CHECKING
from pathlib import PurePosixPath

from .base import ModernFS
from .info import Info
from .memoryfs import ModernMemoryFS

if TYPE_CHECKING:
    from .base import ModernFS


class MountError(Exception):
    """Исключение при конфликтах монтирования."""


class ModernMountFS(ModernFS):
    """ФС, позволяющая «подмонтировать» другие ФС в виртуальные папки."""
    
    def make_dir(self, path: str | PurePosixPath, recreate: bool = False) -> None:
        """
        Создает директорию в соответствующей ФС.
        """
        self.get_info(path)
        
        p_str = str(PurePosixPath(path))
        fs, rel_path = self._delegate(p_str)
        if fs is not self.default_fs:
            fs.make_dir(rel_path, recreate=recreate)
            return
        norm_path = "/" + p_str.strip("/")
        if norm_path == "/":
            if not recreate:
                raise PermissionError("Cannot create root directory")
            return
        self.default_fs.make_dir(p_str, recreate=recreate)
    
    def __init__(self, auto_close: bool = True):
        super().__init__()
        self.auto_close = auto_close
        # default_fs хранит структуру самих точек монтирования
        self.default_fs = ModernMemoryFS()
        # Список кортежей (путь, ФС), отсортированный от самых длинных путей к коротким
        self._mounts: list[tuple[str, ModernFS]] = []
    
    def mount(self, path: str, fs: ModernFS | str) -> None:
        """Монтирует ФС в указанный путь."""
        if isinstance(fs, str):
            from .opener import open_fs
            fs = open_fs(fs)
        
        if fs is self:
            raise ValueError("Cannot mount self")
        
        norm_path = "/" + str(PurePosixPath(path)).strip("/")
        if norm_path == "/":
            norm_path = ""
        
        for m_path, _ in self._mounts:
            if norm_path.startswith(m_path) or m_path.startswith(norm_path):
                raise MountError(f"Mount point '{norm_path}' overlaps with '{m_path}'")
        
        self._mounts.append((norm_path, fs))
        self._mounts.sort(key=lambda x: len(x[0]), reverse=True)
        if norm_path:
            self.default_fs.make_dir(norm_path, recreate=True)
    
    def _delegate(self, path: str) -> tuple[ModernFS, str]:
        """Определяет, какой ФС принадлежит путь и возвращает относительный путь в ней."""
        p = "/" + str(PurePosixPath(path)).strip("/")
        if p == "/": p = ""
        
        for m_path, fs in self._mounts:
            if p.startswith(m_path):
                rel_path = p[len(m_path):] or "/"
                return fs, rel_path
        
        return self.default_fs, path
    
    # --- Делегирование методов ---
    
    def get_info(self, path: str) -> Info:
        fs, rel_path = self._delegate(path)
        return fs.get_info(rel_path)
    
    def list_dir(self, path: str) -> list[str]:
        fs, rel_path = self._delegate(path)
        return fs.list_dir(rel_path)
    
    def open(self, path: str, mode: str = "rb", **kwargs: Any) -> BinaryIO:
        fs, rel_path = self._delegate(path)
        return fs.open(rel_path, mode=mode, **kwargs)
    
    def remove(self, path: str) -> None:
        fs, rel_path = self._delegate(path)
        fs.remove(rel_path)
    
    def close(self) -> None:
        if self.is_closed:
            return
        if self.auto_close:
            for _, fs in self._mounts:
                fs.close()
        self.default_fs.close()
        super().close()
    
    def __repr__(self) -> str:
        return f"ModernMountFS(mounts={len(self._mounts)}, auto_close={self.auto_close})"