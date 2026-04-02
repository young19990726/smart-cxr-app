from dataclasses import asdict, dataclass 
from typing import Dict, Optional


@dataclass
class PatientEntity:
    name: Optional[str]
    gender: Optional[str]
    birth_date: Optional[str]
    id_card_number: Optional[str] = None

    def to_dict(self) -> Dict[str, Optional[str]]:
        return asdict(self)