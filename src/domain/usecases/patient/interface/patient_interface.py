from abc import ABC, abstractmethod
from typing import List

from src.domain.entities.patient import PatientEntity


class IPatientInterface(ABC):
    @abstractmethod
    async def fetch_all_patients(self, access_token: str) -> List[PatientEntity]:
        pass