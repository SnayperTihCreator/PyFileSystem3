import typing

from .base import Opener
from .registry import registry

if typing.TYPE_CHECKING:
    from ..tempfs import ModernTempFS


@registry.install
class TempOpener(Opener):
    """`TempFS` opener."""
    
    protocols = ["temp"]
    
    def open_fs(
            self,
            fs_url,
            parse_result,
            writeable=True,
            create=False,
            cwd=".",
    ) -> "TempFS":
        from ..tempfs import ModernTempFS
        return ModernTempFS(identifier=parse_result.resource)
