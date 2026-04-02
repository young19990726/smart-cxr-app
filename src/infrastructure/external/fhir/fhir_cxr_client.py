import httpx
import os

from typing import Any, Dict, Optional

from src.domain.exceptions import ExternalServiceException


class FHIRCXRClient:
    def __init__(self, cdc_base_url: str):
        self.cdc_base_url = cdc_base_url.rstrip("/")

    async def get_cxr_bundle(self, id_card: str, fhirserver_path) -> Dict[str, Any]:

        # url = f"{self.cdc_base_url}/Patient"
        url = f"{fhirserver_path}/Patient" # 改成作為參數

        headers = {"Content-Type": "application/fhir+json"}

        params = {
            "identifier": id_card,
            "_revinclude:iterate": "*",
            "_include:iterate": "*",
            "_count": "5000"
        }
        
        all_entries = []

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url, headers=headers, params=params)
                response.raise_for_status()

                bundle = response.json()
                all_entries.extend(bundle.get("entry", []))

                # pagination
                while True:
                    next_link = next(
                        (l.get("url") for l in bundle.get("link", []) if l.get("relation") == "next"),
                        None
                    )
                    if not next_link:
                        break

                    response = await client.get(next_link, headers=self.headers)
                    response.raise_for_status()

                    bundle = response.json()
                    all_entries.extend(bundle.get("entry", []))

            merged_bundle = {
                "resourceType": "Bundle",
                "type": "searchset",
                "total": len(all_entries),
                "entry": all_entries,
            }
            return merged_bundle

        except httpx.HTTPError as e:
            raise ExternalServiceException(f"FHIR ImagingStudy fetch failed: {str(e)}")

    async def download_image(self, study_uid: str, series_uid: str, instance_uid: str, endpoint: str) -> Optional[str]:
        wado_url = (
            f"{endpoint}/WADO?"
            f"requestType=WADO&User=ebm&Password=pacs"
            f"&studyUID={study_uid}&seriesUID={series_uid}&objectUID={instance_uid}"
            f"&contentType=image%2Fpng"
        )
        
        folder_path = "./src/utils/file/CXR"
        os.makedirs(folder_path, exist_ok=True)
        filename = os.path.join(folder_path, f"{instance_uid}.png")

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(wado_url)
                if response.status_code == 200:
                    with open(filename, "wb") as f:
                        f.write(response.content)
                    return filename
            return None
        except httpx.HTTPError as e:
            raise ExternalServiceException(f"WADO download failed: {str(e)}")