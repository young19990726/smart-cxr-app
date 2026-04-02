import httpx
import json

from typing import Any

from src.core.config import settings
from src.domain.entities.ecg import ECGPredictionResult
from src.domain.exceptions import ExternalServiceException
from src.domain.usecases.ecg.interface.ecg_interface import IAIECGInterface


class AIECGClient(IAIECGInterface):
    def __init__(self, api_url: str, api_token: str):
        self.url = f"{settings.ECG_API_URL}/api/v1/standard/inference"
        self.token = settings.ECG_API_TOKEN

    async def predict(self, matrix_data: Any) -> ECGPredictionResult:
        async with httpx.AsyncClient(timeout=60.0) as client:
            try:
                payload = {"data": json.dumps(matrix_data.tolist())}
                headers = {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {self.token}"
                }
                response = await client.post(self.url, json=payload, headers=headers)
                response.raise_for_status()
                return ECGPredictionResult(**response.json())
            except httpx.HTTPError as e:
                raise ExternalServiceException(f"AI ECG service error: {str(e)}")