from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import RedirectResponse

from src.dependencies.container import Container
from src.domain.usecases.auth.auth_usecases import AuthUseCases
from src.domain.usecases.cxr.cxr_usecases import CXRUseCases
from src.domain.usecases.ecg.ecg_usecases import ECGUseCases
from src.domain.usecases.patient.patient_usecases import PatientUseCases
from src.entrypoints.http.v1.rest.schemas import (
    CheckTokenSchema, CXRAIResultOutputSchema, ECGBundleOutputSchema,
    ECGAIResultOutputSchema, FHIRCXROutputSchema, FHIRDataInfoSchema,
    OauthCodeSchema, OauthTokenSchema, PatientOutputSchema,
    PatientTokenInfoSchema, TokenInfoSchema
)


router = APIRouter()


# --- Auth Routes ---

@router.get("/launch", tags=["Auth"])
@inject
async def smart_launch(
    iss: str = Query(..., description="FHIR Server URL"),
    launch: str = Query(None, description="Launch token from EHR"),
    redirect_uri: str = Query(..., description="Redirect URI for OAuth2"),
    usecases: AuthUseCases = Depends(Provide[Container.auth_usecases])
):
    """SMART on FHIR EHR Launch 入口，將自動偵測端點並導向認證頁面。"""
    try:
        url = await usecases.get_launch_url(iss, launch, redirect_uri)
        return RedirectResponse(url)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.post("/SMART/SendAuthCodeGetToken", response_model=TokenInfoSchema, tags=["Auth"])
@inject
async def send_auth_code_get_token(
    payload: OauthCodeSchema,
    usecases: AuthUseCases = Depends(Provide[Container.auth_usecases])
):
    """接收 code 與 state，完成 SMART Token 交換。"""
    try:
        token_entity = await usecases.exchange_code_with_state(
            payload.code, payload.state, payload.redirect_uri
        )
        return {
            "message": "Success",
            "access_token": token_entity.access_token,
            "refresh_token": token_entity.refresh_token,
            "patient": token_entity.patient
        }
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/SMART/CheckAuthTokenIsValid", response_model=CheckTokenSchema, tags=["Auth"])
@inject
async def check_token_validity(
    payload: OauthTokenSchema,
    usecases: AuthUseCases = Depends(Provide[Container.auth_usecases])
):
    """檢查權杖有效性。"""
    status_entity = usecases.is_token_expired(payload.access_token)
    return {
        "message": status_entity.message,
        "is_expired": status_entity.is_expired
    }


# --- Patient Routes ---
@router.post("/SMART/SendTokenGetAllPatientData", response_model=PatientOutputSchema, tags=["Patient"])
@inject
async def get_all_patients(
    payload: OauthTokenSchema,
    usecases: PatientUseCases = Depends(Provide[Container.patient_usecases])
):
    """取得所有病患資料。"""
    patients = await usecases.fetch_all_patients(payload.access_token)
    return {"message": "Success", "patients": [p.__dict__ for p in patients]}


# --- CXR Routes ---
@router.post("/AICXR/SendTokenIDNOGetFHIRCXR", response_model=FHIRCXROutputSchema, tags=["CXR"])
@inject
async def get_cxr_bundle(
    payload: PatientTokenInfoSchema,
    usecases: CXRUseCases = Depends(Provide[Container.cxr_usecases])
):
    bundle = await usecases.get_patient_cxr_bundle(payload.idno)
    return {"message": "Success", "fhir_cxr": bundle}


@router.post("/AICXR/SendFHIRCXRGetAIResult", response_model=CXRAIResultOutputSchema, tags=["CXR"])
@inject
async def get_cxr_ai_result(
    payload: FHIRDataInfoSchema,
    usecases: CXRUseCases = Depends(Provide[Container.cxr_usecases])
):
    results = await usecases.get_ai_results(payload.fhir_data)
    return {"message": "Success", "ai_result": results}


# --- ECG Routes ---
@router.post("/AIECG/SendTokenIDNOGetECGBundle", response_model=ECGBundleOutputSchema, tags=["ECG"])
@inject
async def get_ecg_bundle(
    payload: PatientTokenInfoSchema,
    usecases: ECGUseCases = Depends(Provide[Container.ecg_usecases])
):
    bundle = await usecases.get_patient_ecg_bundle(payload.access_token, payload.idno)
    return {"message": "Success", "ecg_bundle": bundle}


@router.post("/AIECG/SendECGBundleGetAIResult", response_model=ECGAIResultOutputSchema, tags=["ECG"])
@inject
async def get_ecg_ai_result(
    payload: FHIRDataInfoSchema,
    usecases: ECGUseCases = Depends(Provide[Container.ecg_usecases])
):
    result = await usecases.get_ai_prediction(payload.fhir_data)
    return {"message": "Success", "ai_result": result.__dict__}
