import httpx

from typing import Any, Dict, List

from src.domain.exceptions import ExternalServiceException


class FHIRPatientClient:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")
        
    async def fetch_all_patients(self, access_token: str) -> List[Dict[str, Any]]:
        
        patients = []
        
        url = f"{self.base_url}/Patient"
        
        self.headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/fhir+json"
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                while url:
                    response = await client.get(url, headers=self.headers)
                    response.raise_for_status()
                    data = response.json()

                    if "entry" in data:
                        for entry in data["entry"]:
                            patients.append(entry["resource"])

                    # 處理分頁
                    next_url = None
                    for link in data.get("link", []):
                        if link.get("relation") == "next":
                            next_url = link.get("url")
                            break
                    url = next_url

            return patients

        except httpx.HTTPError as e:
            raise ExternalServiceException(f"Failed to fetch data from FHIR: {str(e)}") from e