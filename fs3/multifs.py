from __future__ import annotations
from typing import BinaryIO, Any, Iterable
from attrs import define, field

from .base import ModernFS
from .info import Info
from .errors import ResourceNotFound, ResourceReadOnly


@define(frozen=True, order=True)
class _FSEntry:
    priority: int
    sort_index: int
    name: str = field(order=False)
    fs: ModernFS = field(order=False)


class ModernMultiFS(ModernFS):
    """ФС, объединяющая несколько других ФС в один виртуальный вид."""
    
    def __init__(self, auto_close: bool = True):
        super().__init__()
        self._auto_close = auto_close
        self._filesystems: dict[str, _FSEntry] = {}
        self._write_fs: ModernFS | None = None
        self._sort_counter = 0
    
    def add_fs(self, name: str, fs: ModernFS, write: bool = False, priority: int = 0) -> None:
        """Добавляет слой в стек."""
        entry = _FSEntry(
            priority=-priority,
            sort_index=self._sort_counter,
            name=name,
            fs=fs
        )
        self._filesystems[name] = entry
        self._sort_counter += 1
        
        if write:
            self._write_fs = fs
    
    def _get_layers(self) -> Iterable[ModernFS]:
        """Возвращает список ФС в порядке приоритета."""
        return [e.fs for e in sorted(self._filesystems.values())]
    
    def _delegate_read(self, path: str) -> ModernFS:
        """Находит первую ФС, в которой существует данный путь."""
        for fs in self._get_layers():
            if fs.exists(path):
                return fs
        raise ResourceNotFound(path)
    
    def _delegate_write(self, path: str) -> ModernFS:
        """Возвращает ФС для записи или кидает ошибку."""
        if self._write_fs is None:
            raise ResourceReadOnly(path)
        return self._write_fs
    
    def get_info(self, path: str) -> Info:
        return self._delegate_read(path).get_info(path)
    
    def list_dir(self, path: str) -> list[str]:
        found = False
        contents: set[str] = set()
        for fs in self._get_layers():
            try:
                contents.update(fs.list_dir(path))
                found = True
            except ResourceNotFound:
                continue
        
        if not found:
            raise ResourceNotFound(path)
        return sorted(list(contents))
    
    def open(self, path: str, mode: str = "rb", **kwargs: Any) -> BinaryIO:
        is_write = any(m in mode for m in "wax+")
        fs = self._delegate_write(path) if is_write else self._delegate_read(path)
        return fs.open(path, mode=mode, **kwargs)
    
    def make_dir(self, path: str, recreate: bool = False) -> None:
        self._delegate_write(path).make_dir(path, recreate=recreate)
    
    def remove(self, path: str) -> None:
        self._delegate_read(path).remove(path)
    
    def close(self) -> None:
        if self.is_closed:
            return
        if self._auto_close:
            for entry in self._filesystems.values():
                entry.fs.close()
        self._filesystems.clear()
        super().close()