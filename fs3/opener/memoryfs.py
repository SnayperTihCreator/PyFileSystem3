from typing import TYPE_CHECKING

from .base import Opener
from .registry import registry

if TYPE_CHECKING:
    from ..memoryfs import ModernMemoryFS
    from .parse import ParseResult


@registry.install
class MemOpener(Opener):
    """Опенер для ModernMemoryFS."""
    
    protocols = ["mem"]
    
    def open_fs(
            self,
            fs_url: str,
            parse_result: ParseResult,
            writeable: bool = True,
            create: bool = False,
            cwd: str = ".",
    ) -> "ModernMemoryFS":
        from ..memoryfs import ModernMemoryFS
        return ModernMemoryFS()
