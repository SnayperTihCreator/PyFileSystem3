from typing import TYPE_CHECKING
from pathlib import Path

from .base import Opener
from .registry import registry

if TYPE_CHECKING:
    from ..osfs import ModernOSFS
    from .parse import ParseResult


@registry.install
class OSFSOpener(Opener):
    """Опенер для ModernOSFS.

    Поддерживает протоколы:
    - file:// (стандарт для локальных файлов)
    - osfs:// (явное указание системной ФС)
    """
    
    protocols = ["file", "osfs"]
    
    def open_fs(
            self,
            fs_url: str,
            parse_result: ParseResult,
            writeable: bool = True,
            create: bool = False,
            cwd: str = ".",
    ) -> ModernOSFS:
        from ..osfs import ModernOSFS
        resource = parse_result.resource
        base_path = Path(cwd) / Path(resource).expanduser()
        resolved_path = base_path.resolve()
        
        return ModernOSFS(resolved_path, create=create)
