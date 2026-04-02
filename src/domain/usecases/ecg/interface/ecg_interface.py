from abc import ABC, abstractmethod
from typing import Any, Dict

from src.domain.entities.ecg import ECGPredictionResult


class IECGInterface(ABC):
    @abstractmethod
    async def get_ecg_bundle(self, token: str, id_card: str) -> Dict[str, Any]:
        pass

    @abstractmethod
    async def generate_svg(self, observation: Dict[str, Any], ratio: float) -> str:
        pass


class IAIECGInterface(ABC):
    @abstractmethod
    async def predict(self, matrix_data: Any) -> ECGPredictionResult:
        pass