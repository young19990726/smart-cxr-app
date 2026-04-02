import httpx
import jwt

from datetime import datetime, timezone
from typing import Any, Dict

from src.domain.exceptions import ExternalServiceException


class KeycloakClient:
    def __init__(self, keycloak_url: str, realm_name: str, client_id: str, client_secret: str, redirect_uri: str):
        self.token_url = f"{keycloak_url}/realms/{realm_name}/protocol/openid-connect/token"
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri

    async def fetch_token(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                response = await client.post(self.token_url, data=payload)
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as e:
                raise ExternalServiceException(f"Keycloak auth failed: {str(e)}")

    def decode_and_check_expiry(self, token: str) -> bool:
        try:
            decoded = jwt.decode(token, options={"verify_signature": False, "verify_aud": False, "verify_exp": True})
            exp = decoded.get("exp")
            if not exp: return True
            return datetime.now(timezone.utc) >= datetime.fromtimestamp(exp, timezone.utc)
        except Exception:
            return True