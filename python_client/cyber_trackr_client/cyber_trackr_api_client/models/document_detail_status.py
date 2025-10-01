from enum import Enum

class DocumentDetailStatus(str, Enum):
    ACCEPTED = "accepted"
    DEPRECATED = "deprecated"
    DRAFT = "draft"

    def __str__(self) -> str:
        return str(self.value)
