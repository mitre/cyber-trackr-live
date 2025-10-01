from enum import Enum

class RmfControlDetailBaselineItem(str, Enum):
    HIGH = "HIGH"
    LOW = "LOW"
    MODERATE = "MODERATE"
    PRIVACY = "PRIVACY"

    def __str__(self) -> str:
        return str(self.value)
