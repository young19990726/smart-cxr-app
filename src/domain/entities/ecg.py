from dataclasses import dataclass
from typing import Any, Dict


@dataclass
class ECGPredictionResult:
    result: Dict[str, Any]
    message: str = "Success"