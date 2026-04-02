from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class CXRRiskItem:
    item: str
    value: float
    risk: Optional[str] = None


@dataclass
class CXREntity:
    image_base64: str
    ai_result: List[CXRRiskItem] = field(default_factory=list)