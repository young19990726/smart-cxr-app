import httpx
import jwt

from datetime import datetime, timezone
from typing import Any, Dict, Optional

from src.domain.exceptions import ExternalServiceException


class SmartAuthClient:
    """SMART on FHIR 認證服務客戶端，支援動態端點偵測。"""

    def __init__(self, client_id: str, client_secret: str):
        self.client_id = client_id
        self.client_secret = client_secret

    async def fetch_discovery_config(self, iss: str) -> Dict[str, str]:
        """從 FHIR Server 偵測認證端點。"""
        async with httpx.AsyncClient(timeout=10.0) as client:
            try:
                # 嘗試 .well-known/smart-configuration
                url = f"{iss.rstrip('/')}/.well-known/smart-configuration"
                response = await client.get(url)
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "authorize": data.get("authorization_endpoint"),
                        "token": data.get("token_endpoint")
                    }
                
                # 嘗試 /metadata
                url = f"{iss.rstrip('/')}/metadata"
                response = await client.get(url)
                response.raise_for_status()
                data = response.json()
                
                auth_url = None
                token_url = None
                
                for rest in data.get("rest", []):
                    for extension in rest.get("security", {}).get("extension", []):
                        if extension.get("url") == "http://fhir-navigation.static.agile.hca.local/StructureDefinition/extension-rest-security-service":
                            # 這邊通常會有多個 extension
                            for sub in extension.get("extension", []):
                                if sub.get("url") == "authorize":
                                    auth_url = sub.get("valueUri")
                                elif sub.get("url") == "token":
                                    token_url = sub.get("valueUri")
                
                if auth_url and token_url:
                    return {"authorize": auth_url, "token": token_url}
                    
                raise ExternalServiceException("Cannot find SMART endpoints in metadata")
                
            except httpx.HTTPError as e:
                raise ExternalServiceException(f"Discovery failed for {iss}: {str(e)}")

    async def fetch_token(self, token_url: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """呼叫 Token Endpoint。"""
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                # 根據 SMART 規範，通常需要 Basic Auth 或在 Body 中包含 client_secret
                auth = (self.client_id, self.client_secret)
                response = await client.post(token_url, data=payload, auth=auth)
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as e:
                error_msg = response.text if 'response' in locals() else str(e)
                raise ExternalServiceException(f"Token exchange failed: {error_msg}")

    def decode_and_check_expiry(self, token: str) -> bool:
        """解析 JWT 並檢查過期。"""
        try:
            # 我們這裡只做簡單的過期檢查，不做簽名驗證（SMART Token 應由 Resource Server 驗證）
            decoded = jwt.decode(token, options={"verify_signature": False, "verify_aud": False, "verify_exp": True})
            exp = decoded.get("exp")
            if not exp: return True
            return datetime.now(timezone.utc) >= datetime.fromtimestamp(exp, timezone.utc)
        except Exception:
            return True
