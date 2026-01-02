import io
import time
from datetime import datetime, timezone
from threading import RLock
from typing import Optional, BinaryIO
from pathlib import PurePosixPath
from attrs import define, field

from .base import ModernFS
from .enums import ResourceType
from .info import Info


@define(slots=True)
class Node:
    name: str
    type: ResourceType
    children: dict[str, "Node"] = field(factory=dict)
    data: io.BytesIO = field(factory=io.BytesIO)
    mtime: float = field(factory=time.time)
    ctime: float = field(factory=time.time)
    
    def to_info(self) -> Info:
        return Info(
            name=self.name or "/",
            type=self.type,
            size=0 if self.type == ResourceType.DIRECTORY else self.data.getbuffer().nbytes,
            modified=datetime.fromtimestamp(self.mtime, tz=timezone.utc),
            created=datetime.fromtimestamp(self.ctime, tz=timezone.utc)
        )


class ModernMemoryFS(ModernFS):
    def __init__(self):
        self._root = Node(name="", type=ResourceType.DIRECTORY)
        self._lock = RLock()
    
    def _get_node(self, path: PurePosixPath) -> Optional[Node]:
        current = self._root
        for part in path.parts:
            if part == "/": continue
            if part not in current.children:
                return None
            current = current.children[part]
        return current
    
    def get_info(self, path: str | PurePosixPath) -> Info:
        p = self._normalize_path(path)
        with self._lock:
            node = self._get_node(p)
            if not node:
                raise FileNotFoundError(f"Path not found: {p}")
            return node.to_info()
    
    def list_dir(self, path: str | PurePosixPath) -> list[str]:
        p = self._normalize_path(path)
        with self._lock:
            node = self._get_node(p)
            if not node: raise FileNotFoundError(p)
            if node.type != ResourceType.DIRECTORY: raise NotADirectoryError(p)
            return sorted(node.children.keys())
    
    def open(self, path: str | PurePosixPath, mode: str = "rb", **kwargs) -> BinaryIO:
        p = self._normalize_path(path)
        with self._lock:
            parent = self._get_node(p.parent)
            if not parent or parent.type != ResourceType.DIRECTORY:
                raise FileNotFoundError(f"Parent directory for {p} not found")
            
            node = parent.children.get(p.name)
            
            if any(m in mode for m in "wax"):
                if node and "x" in mode: raise FileExistsError(p)
                if node and node.type == ResourceType.DIRECTORY: raise IsADirectoryError(p)
                
                if not node:
                    node = Node(name=p.name, type=ResourceType.FILE)
                    parent.children[p.name] = node
                
                if "w" in mode:
                    node.data = io.BytesIO()
                node.mtime = time.time()
            
            if not node: raise FileNotFoundError(p)
            return node.data  # Тут можно добавить враппер для обновления mtime при закрытии
    
    def make_dir(self, path: str | PurePosixPath, recreate: bool = False) -> None:
        p = self._normalize_path(path)
        if p == PurePosixPath("/"):
            if not recreate: raise FileExistsError("root")
            return
        
        with self._lock:
            parent = self._get_node(p.parent)
            if not parent: raise FileNotFoundError(f"Parent for {p} not found")
            
            if p.name in parent.children:
                if not recreate: raise FileExistsError(p)
            else:
                parent.children[p.name] = Node(name=p.name, type=ResourceType.DIRECTORY)
