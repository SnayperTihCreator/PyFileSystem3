from __future__ import annotations
import abc
from typing import ClassVar, TYPE_CHECKING

from .parse import ParseResult

if TYPE_CHECKING:
    from ..base import ModernFS


class Opener(abc.ABC):
    """Абстрактный базовый класс для открытия файловых систем.

    Каждый плагин (OSFS, S3FS, FTPFS) должен реализовать свой Opener.
    """
    protocols: ClassVar[list[str]] = []
    
    def __repr__(self) -> str:
        return f"<opener {self.protocols!r}>"
    
    @abc.abstractmethod
    def open_fs(
            self,
            fs_url: str,
            parse_result: ParseResult,
            writeable: bool = True,
            create: bool = False,
            cwd: str = ".",
    ) -> "ModernFS":
        """Создает экземпляр ФС из URL."""
        raise NotImplementedError
