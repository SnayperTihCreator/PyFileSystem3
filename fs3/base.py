from abc import ABC, abstractmethod
from pathlib import PurePosixPath
from typing import BinaryIO


class ModernFS(ABC):
    @staticmethod
    def _normalize_path(path: str | PurePosixPath) -> PurePosixPath:
        """Приводит любой путь к абсолютному виду внутри виртуальной ФС."""
        p = PurePosixPath(path)
        if not p.is_absolute():
            return PurePosixPath("/") / p
        return p
    
    @abstractmethod
    def get_info(self, path: str | PurePosixPath) -> Info:
        pass
    
    @abstractmethod
    def open(self, path: str | PurePosixPath, mode: str = "rb", **kwargs) -> BinaryIO:
        pass
    
    @abstractmethod
    def list_dir(self, path: str | PurePosixPath) -> list[str]:
        pass
    
    @abstractmethod
    def make_dir(self, path: str | PurePosixPath, recreate: bool = False) -> None:
        pass
