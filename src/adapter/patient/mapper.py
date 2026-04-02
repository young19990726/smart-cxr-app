from typing import Any, Dict

from fhirclient.models.patient import Patient as FHIRPatientModel

from src.domain.entities.patient import PatientEntity


class PatientMapper:
    @staticmethod
    def to_entity(raw_data: Dict[str, Any]) -> PatientEntity:
        fhir_patient = FHIRPatientModel(raw_data)
        
        name = ""
        if fhir_patient.name and len(fhir_patient.name) > 0:
            name = fhir_patient.name[0].text or ""

        gender = fhir_patient.gender
        birth_date = fhir_patient.birthDate.isostring if fhir_patient.birthDate else None

        id_card_number = None
        if fhir_patient.identifier:
            for identifier in fhir_patient.identifier:
                if identifier.type and identifier.type.coding and identifier.type.coding[0].code == "NNxxx":
                    id_card_number = identifier.value
                    break

        return PatientEntity(
            name=name,
            gender=gender,
            birth_date=birth_date,
            id_card_number=id_card_number
        )