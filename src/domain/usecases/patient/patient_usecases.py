from typing import List

from src.domain.entities.patient import PatientEntity
from src.domain.usecases.patient.interface.patient_interface import IPatientInterface


class PatientUseCases:
    def __init__(self, interface: IPatientInterface):
        self._interface = interface

    async def fetch_all_patients(self, access_token: str) -> List[PatientEntity]:
        return await self._interface.fetch_all_patients(access_token)