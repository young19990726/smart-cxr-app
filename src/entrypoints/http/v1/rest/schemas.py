from pydantic import BaseModel
from typing import Any, Dict, List, Optional


# --- Auth ---
class SmartLaunchSchema(BaseModel):
    iss: str
    launch: Optional[str] = None
    redirect_uri: str

class OauthCodeSchema(BaseModel):
    code: str
    state: str
    redirect_uri: str

class TokenInfoSchema(BaseModel):
    message: str
    access_token: str
    refresh_token: Optional[str] = None
    patient: Optional[str] = None

class CheckTokenSchema(BaseModel):
    message: str
    is_expired: bool

class OauthTokenSchema(BaseModel):
    access_token: str

class OauthRefreshTokenSchema(BaseModel):
    refresh_token: str

# --- Patient ---
class PatientOutputSchema(BaseModel):
    message: str
    patients: List[Dict[str, Any]]

# --- FHIR ---
class FHIRDataInfoSchema(BaseModel):
    fhir_data: Dict[str, Any]

# --- CXR ---
class PatientTokenInfoSchema(BaseModel):
    idno: str
    access_token: str
    fhirserver_path: str

class FHIRCXROutputSchema(BaseModel):
    message: str
    fhir_cxr: Dict[str, Any]

class RiskInfoSchema(BaseModel):
    value: float
    risk: Optional[str] = None
    item: str

class CXRAIResultSchema(BaseModel):
    image_base64: str
    ai_result: List[RiskInfoSchema]

class CXRAIResultOutputSchema(BaseModel):
    message: str
    ai_result: Optional[List[CXRAIResultSchema]]

# --- ECG ---
class ECGBundleOutputSchema(BaseModel):
    message: str
    ecg_bundle: Dict[str, Any]

class ECGAIResultOutputSchema(BaseModel):
    message: str
    ai_result: Dict[str, Any]
