from pathlib import Path
from typing import Any, Dict

from src.domain.exceptions import ExternalServiceException
from src.domain.usecases.ecg.interface.ecg_interface import IECGInterface
from src.infrastructure.external.fhir.fhir_ecg_client import FHIRECGClient


class FHIRECGAdapter(IECGInterface):
    def __init__(self, client: FHIRECGClient, template_path: str, output_dir: str):
        self.client = client
        self._template_path = Path(template_path)
        self._output_dir = Path(output_dir)
        self._output_dir.mkdir(parents=True, exist_ok=True)

    async def get_ecg_bundle(self, token: str, id_card: str) -> Dict[str, Any]:
        return await self.client.get_ecg_bundle(token, id_card)

    async def generate_svg(self, observation: Dict[str, Any], ratio: float) -> str:
        return await self.client.generate_svg(observation, ratio, self._template_path, self._output_dir)