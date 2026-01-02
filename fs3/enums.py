from enum import IntEnum, auto


class ResourceType(IntEnum):
    UNKNOWN = auto()
    DIRECTORY = auto()
    FILE = auto()
