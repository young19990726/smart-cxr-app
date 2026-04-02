from dataclasses import dataclass
from typing import Optional


@dataclass
class DiscoveryConfig:
    """SMART on FHIR 動態偵測到的端點配置。"""
    authorization_endpoint: str
    token_endpoint: str


@dataclass
class SmartState:
    """SMART on FHIR 的 state 酬載，用於在 Callback 時找回原始 iss。"""
    nonce: str
    iss: str


@dataclass
class TokenEntity:
    """權杖實體，包含 SMART 流程回傳的 patient ID。"""
    access_token: str
    refresh_token: Optional[str] = None
    patient: Optional[str] = None
    message: str = "Success"


@dataclass
class TokenStatusEntity:
    """權杖狀態實體。"""
    is_expired: bool
    message: str = "Success"
