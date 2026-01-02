from datetime import datetime

from attrs import define, field

from fs3.enums import ResourceType


@define(frozen=True)
class Info:
    name: str
    type: ResourceType
    size: int = 0
    modified: datetime | None = None
    created: datetime | None = None
    metadata: dict = field(factory=dict)
    
    @property
    def is_dir(self) -> bool:
        return self.type == ResourceType.DIRECTORY
    
    @property
    def is_file(self) -> bool:
        return self.type == ResourceType.FILE
