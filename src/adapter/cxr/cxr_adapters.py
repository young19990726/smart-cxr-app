from typing import Any, Dict, List, Optional

from src.domain.usecases.cxr.interface.cxr_interface import IAIInterface, ICXRInterface
from src.infrastructure.external.ai.cxr_ai_client import AICXRClient
from src.infrastructure.external.fhir.fhir_cxr_client import FHIRCXRClient


class FHIRCXRAdapter(ICXRInterface):
    def __init__(self, client: FHIRCXRClient):
        self._client = client

    async def get_cxr_bundle(self, id_card: str, fhirserver_path) -> Dict[str, Any]:
        return await self._client.get_cxr_bundle(id_card, fhirserver_path)

    async def download_image(self, study_uid: str, series_uid: str, instance_uid: str, endpoint: str) -> Optional[str]:
        return await self._client.download_image(study_uid, series_uid, instance_uid, endpoint)


class AICXRAdapter(IAIInterface):
    def __init__(self, client: AICXRClient):
        self._client = client

    async def extract_features(self, image_path: str) -> Optional[Dict[str, Any]]:
        return await self._client.extract_features(image_path)

    async def predict_risk(self, features: Dict[str, Any]) -> Optional[List[Dict[str, Any]]]:
        return await self._client.predict_risk(features)