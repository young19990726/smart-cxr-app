from dependency_injector import containers, providers

from src.adapter.auth.smart_auth_adapter import SmartAuthAdapter
from src.adapter.cxr.cxr_adapters import AICXRAdapter, FHIRCXRAdapter
from src.adapter.ecg.ecg_adapters import FHIRECGAdapter
from src.adapter.patient.fhir_patient_adapter import FHIRPatientAdapter
from src.core.config import settings
from src.domain.usecases.auth.auth_usecases import AuthUseCases
from src.domain.usecases.cxr.cxr_usecases import CXRUseCases
from src.domain.usecases.ecg.ecg_usecases import ECGUseCases
from src.domain.usecases.patient.patient_usecases import PatientUseCases
from src.infrastructure.external.ai.cxr_ai_client import AICXRClient
from src.infrastructure.external.ai.ecg_ai_client import AIECGClient
from src.infrastructure.external.auth.smart_auth_client import SmartAuthClient
from src.infrastructure.external.fhir.fhir_cxr_client import FHIRCXRClient
from src.infrastructure.external.fhir.fhir_ecg_client import FHIRECGClient
from src.infrastructure.external.fhir.fhir_patient_client import FHIRPatientClient


class Container(containers.DeclarativeContainer):

    wiring_config = containers.WiringConfiguration(modules=["src.entrypoints.http.v1.rest.routes"])

    # --- Infrastructure ---
    smart_auth_client = providers.Singleton(
        SmartAuthClient,
        client_id=settings.CLIENT_ID,
        client_secret=settings.CLIENT_SECRET
    )

    fhir_patient_client = providers.Singleton(
        FHIRPatientClient,
        base_url=settings.FHIR_BASE_URL
    )

    fhir_cxr_client = providers.Singleton(
        FHIRCXRClient,
        cdc_base_url=settings.CDC_FHIR_BASE_URL
    )

    ai_cxr_client = providers.Singleton(
        AICXRClient,
        feature_url=settings.FEATURE_URL,
        predict_url=settings.PREDICT_URL,
        username=settings.FEATURE_AUTH_USERNAME,
        password=settings.FEATURE_AUTH_PASSWORD,
        predict_auth=settings.PREDICT_AUTH
    )

    fhir_ecg_client = providers.Singleton(
        FHIRECGClient,
        base_url=settings.FHIR_BASE_URL
    )

    ai_ecg_client = providers.Singleton(
        AIECGClient,
        api_url=settings.ECG_API_URL,
        api_token=settings.ECG_API_TOKEN
    )

    # --- Adapters ---
    auth_adapter = providers.Factory(
        SmartAuthAdapter,
        client=smart_auth_client
    )

    patient_adapter = providers.Factory(
        FHIRPatientAdapter,
        client=fhir_patient_client
    )

    cxr_fhir_adapter = providers.Factory(
        FHIRCXRAdapter,
        client=fhir_cxr_client
    )

    cxr_ai_adapter = providers.Factory(
        AICXRAdapter,
        client=ai_cxr_client
    )

    ecg_adapter = providers.Factory(
        FHIRECGAdapter,
        client=fhir_ecg_client,
        template_path="src/utils/file/ECG/4df5de00-93d3-11ee-4823-001836310029.svg",
        output_dir="src/utils/file/ECG"
    )

    # --- Use Cases ---
    auth_usecases = providers.Factory(
        AuthUseCases,
        interface=auth_adapter,
        client_id=settings.CLIENT_ID
    )

    patient_usecases = providers.Factory(
        PatientUseCases,
        interface=patient_adapter
    )

    cxr_usecases = providers.Factory(
        CXRUseCases,
        cxr_interface=cxr_fhir_adapter,
        ai_interface=cxr_ai_adapter
    )

    ecg_usecases = providers.Factory(
        ECGUseCases,
        ecg_interface=ecg_adapter,
        ai_interface=ai_ecg_client
    )
