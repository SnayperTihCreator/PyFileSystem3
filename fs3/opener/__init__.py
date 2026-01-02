from .base import Opener
from .parse import parse_fs_url as parse
from .registry import registry

from . import memoryfs, osfs

open_fs = registry.open_fs
manage_fs = registry.manage_fs

__all__ = [
    "registry",
    "Opener",
    "open_fs",
    "manage_fs",
    "parse"
]