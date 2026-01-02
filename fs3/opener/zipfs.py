from __future__ import annotations
from typing import TYPE_CHECKING

from .base import Opener
from .registry import registry
from ..errors import CreateFailed
from .parse import ParseResult

if TYPE_CHECKING:
    from ..zipfs import ModernZipFS


@registry.install
class ZipOpener(Opener):
    """Опенер для ModernZipFS.

    Поддерживает протокол 'zip'.
    Пример URL: zip://archive.zip
    """
    protocols = ["zip"]
    
    def open_fs(
            self,
            fs_url: str,
            parse_result: ParseResult,
            writeable: bool = True,
            create: bool = False,
            cwd: str = ".",
    ) -> "ModernZipFS":
        from ..zipfs import ModernZipFS
        if writeable and not create:
            raise CreateFailed("Cannot open an existing ZIP file for in-place modification. Use create=True.")
        return ModernZipFS(
            file=parse_result.resource,
            write=create
        )