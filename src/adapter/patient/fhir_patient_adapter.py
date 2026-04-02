from typing import List

from src.adapter.patient.mapper import PatientMapper
from src.domain.entities.patient import PatientEntity
from src.domain.usecases.patient.interface.patient_interface import IPatientInterface
from src.infrastructure.external.fhir.fhir_patient_client import FHIRPatientClient


class FHIRPatientAdapter(IPatientInterface):
    def __init__(self, client: FHIRPatientClient):
        self.client = client

    async def fetch_all_patients(self, access_token: str) -> List[PatientEntity]:
        raw_patients = await self.client.fetch_all_patients(access_token)
        return [PatientMapper.to_entity(p) for p in raw_patients]