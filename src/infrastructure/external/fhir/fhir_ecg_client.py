import asyncio
import httpx
import xml.etree.ElementTree as ET

from typing import Any, Dict

from src.domain.exceptions import ExternalServiceException


class FHIRECGClient:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")
        self.headers = {"Content-Type": "application/fhir+json"}

    async def get_ecg_bundle(self, token: str, id_card: str) -> Dict[str, Any]:
        
        url = f"{self.base_url}/Bundle?composition.patient.identifier={id_card}"
        
        headers = {**self.headers, "Authorization": f"Bearer {token}"}
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url, headers=headers)
                response.raise_for_status()
                bundle = response.json()

                if not bundle.get("entry"):
                    raise ValueError("No ECG bundles found for the given ID card number.")

                return bundle["entry"][0]['resource']

        except httpx.HTTPError as e:
            raise ExternalServiceException(f"FHIR ECG Bundle fetch failed: {str(e)}")

    async def generate_svg(self, observation: Dict[str, Any], ratio: float, template_path: str, output_dir: str) -> str:
        def _generate():
            lead_mapping = {
                'leadI': 'Lead I', 'leadII': 'Lead II', 'leadIII': 'Lead III',
                'leadaVR': 'Lead aVR', 'leadaVL': 'Lead aVL', 'leadaVF': 'Lead aVF',
                'leadV1': 'Lead V1', 'leadV2': 'Lead V2', 'leadV3': 'Lead V3',
                'leadV4': 'Lead V4', 'leadV5': 'Lead V5', 'leadV6': 'Lead V6'
            }

            ET.register_namespace("", "http://www.w3.org/2000/svg")
            ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")

            tree = ET.parse(template_path)
            root = tree.getroot()

            for g in root.findall("{http://www.w3.org/2000/svg}g"):
                if g.attrib.get("id") == "waveformSegment":
                    for child in g:
                        lead_id = child.attrib.get("id")

                        if lead_id not in lead_mapping:
                            continue

                        lead_name = lead_mapping[lead_id]

                        data = self._find_lead_data(observation, lead_name)
                        if not data:
                            continue

                        processed = self._process_sampled_data(data, ratio)

                        for path in child.findall("{http://www.w3.org/2000/svg}path"):
                            if path.attrib.get("id") == "wavedata":
                                template = path.attrib["d"][:8]
                                path.attrib["d"] = template + processed

            output_path = output_dir / "output.svg"
            tree.write(output_path, encoding="utf-8", xml_declaration=True)

            return str(output_path)

        return await asyncio.to_thread(_generate)

    def _find_lead_data(self, resource: Dict[str, Any], display_name: str) -> str:
        for component in resource.get('component', []):
            for coding in component.get('code', {}).get('coding', []):
                if coding.get('display') == display_name:
                    return component.get('valueSampledData', {}).get('data')
        return ""

    def _process_sampled_data(self, raw_data: str, ratio: float) -> str:
        values = [float(x) * ratio for x in raw_data.split() if x]
        processed = []
        for i, val in enumerate(values):
            processed.append(f"{i * 0.5:.2f}")
            processed.append(f"{val:.6f}")
        return " ".join(processed)