import numpy as np
import pandas as pd

from typing import Any, Dict

from src.domain.entities.ecg import ECGPredictionResult
from src.domain.usecases.ecg.interface.ecg_interface import IAIECGInterface, IECGInterface
from src.utils.ecg_processor import ECGFilter, fhir_to_ecg_signals


class ECGUseCases:
    def __init__(self, ecg_interface: IECGInterface, ai_interface: IAIECGInterface):
        self.ecg_filter = ECGFilter()
        self._ecg_interface = ecg_interface
        self._ai_interface = ai_interface
        self._ratio = -3.0

    async def get_ecg_bundle(self, token: str, id_card: str) -> Dict[str, Any]:
        return await self._ecg_interface.get_ecg_bundle(token, id_card)
    
    async def generate_svg(self, ecg_bundle: Dict[str, Any]) -> str:
        observation = self._extract_observation(ecg_bundle)
        return await self._ecg_interface.generate_svg(observation, self._ratio)

    def _extract_observation(self, ecg_bundle: Dict[str, Any]) -> Dict[str, Any]:
        """從 Bundle 提取最後一個 Observation。"""
        if 'entry' not in ecg_bundle or not ecg_bundle['entry']:
            raise ValueError("No resources found in bundle")
        
        for entry in reversed(ecg_bundle['entry']):
            resource = entry.get('resource', {})
            if resource.get('resourceType') == 'Observation':
                return resource
        
        raise ValueError("No Observation found in ECG bundle")

    async def get_aiecg_results(self, ecg_bundle: Dict[str, Any]) -> ECGPredictionResult:
        ecg_signals = fhir_to_ecg_signals(ecg_bundle)
        fhir_df = pd.DataFrame(ecg_signals)
        ecg_data = self.ecg_filter.run(raw_ecg=fhir_df) # torch.Size([1, 5000, 12])
        matrix = ecg_data.squeeze(0).detach().cpu().numpy() 
        matrix_fhir = matrix.T
        matrix_fhir = np.round(matrix_fhir, 6)

        return await self._ai_interface.predict(matrix_fhir)