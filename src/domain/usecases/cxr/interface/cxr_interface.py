from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from src.domain.entities.cxr import CXREntity


class ICXRInterface(ABC):
    @abstractmethod
    async def get_cxr_bundle(self, id_card: str, fhirserver_path: str) -> Dict[str, Any]:
        pass

    @abstractmethod
    async def download_image(self, study_uid: str, series_uid: str, instance_uid: str, endpoint: str) -> Optional[str]:
        pass


class IAIInterface(ABC):
    @abstractmethod
    async def extract_features(self, image_path: str) -> Optional[Dict[str, Any]]:
        pass

    @abstractmethod
    async def predict_risk(self, features: Dict[str, Any]) -> Optional[List[Dict[str, Any]]]:
        pass