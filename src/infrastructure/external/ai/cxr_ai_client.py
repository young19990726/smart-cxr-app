import httpx
import os

from typing import Any, Dict, List, Optional

from src.domain.exceptions import ExternalServiceException


class AICXRClient:
    def __init__(self, feature_url: str, predict_url: str, predict_auth: str, username: str, password: str):
        self.feature_url = feature_url
        self.predict_url = predict_url
        self.feature_auth = (username, password)
        self.predict_auth = predict_auth
        
    async def extract_features(self, image_path: str) -> Optional[Dict[str, Any]]:
        async with httpx.AsyncClient(verify=False, timeout=500.0, auth=self.feature_auth) as client:
            try:
                with open(image_path, "rb") as f:
                    response = await client.post(
                        url=self.feature_url,
                        headers={"accept": "application/json"},
                        files={"file": (os.path.basename(image_path), f, "image/png")},
                    )
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as e:
                raise ExternalServiceException(f"AI Feature extraction failed: {str(e)}")

    async def predict_risk(self, features: Dict[str, Any]) -> Optional[List[Dict[str, Any]]]:
        async with httpx.AsyncClient(verify=False, timeout=500.0) as client:
            try:
                response = await client.post(
                    url=self.predict_url,
                    headers={
                        "accept": "application/json",
                        "Authorization": self.predict_auth,
                    },
                    json=features,
                )
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as e:
                raise ExternalServiceException(f"AI Prediction failed: {str(e)}")