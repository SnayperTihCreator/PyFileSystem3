from __future__ import annotations
from typing import TYPE_CHECKING

from .base import Opener
from .registry import registry
from .parse import ParseResult

if TYPE_CHECKING:
    from ..base import ModernFS


@registry.install
class AppFSOpener(Opener):
    """Опенер для системных директорий приложения."""
    
    protocols = ["userdata", "userconf", "sitedata", "siteconf", "usercache", "userlog"]
    
    def open_fs(
            self,
            fs_url: str,
            parse_result: ParseResult,
            writeable: bool = True,
            create: bool = False,
            cwd: str = ".",
    ) -> ModernFS:
        from .. import appfs
        from ..subfs import SubFS
        
        protocol_mapping = {
            "userdata": appfs.UserDataFS,
            "userconf": appfs.UserConfigFS,
            "sitedata": appfs.SiteDataFS,
            "usercache": appfs.UserCacheFS,
            "userlog": appfs.UserLogFS,
        }
        
        fs_class = protocol_mapping[parse_result.protocol]
        resource, delim, sub_path = parse_result.resource.partition("/")
        tokens = resource.split(":")
        appname = tokens[0]
        author = tokens[1] if len(tokens) > 1 else None
        version = tokens[2] if len(tokens) > 2 else None
        
        if not appname:
            raise ValueError(f"Invalid {parse_result.protocol} URL: appname is required")
        
        app_fs = fs_class(
            appname=appname,
            author=author,
            version=version,
            create=create
        )
        
        if delim and sub_path:
            if create:
                app_fs.make_dir(sub_path, recreate=True)
            return SubFS(app_fs, sub_path, close_parent=True)
        
        return app_fs
