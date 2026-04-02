import base64
import json
import uuid

from urllib.parse import urlencode

from src.domain.entities.auth import DiscoveryConfig, SmartState, TokenEntity, TokenStatusEntity
from src.domain.usecases.auth.interface.auth_interface import IAuthInterface


class AuthUseCases:
    """認證業務用例，實作 SMART on FHIR 標準流程。"""

    def __init__(self, interface: IAuthInterface, client_id: str):
        self._interface = interface
        self._client_id = client_id

    async def get_launch_url(self, iss: str, launch: str, redirect_uri: str) -> str:
        """根據 iss 動態偵測並生成 Launch Redirect URL。"""
        config: DiscoveryConfig = await self._interface.discover_endpoints(iss)
        
        # 產生 state
        nonce = str(uuid.uuid4())
        state_data = {"nonce": nonce, "iss": iss}
        state_payload = base64.urlsafe_b64encode(json.dumps(state_data).encode()).decode().rstrip("=")

        params = {
            "response_type": "code",
            "client_id": self._client_id,
            "redirect_uri": redirect_uri,
            "scope": "launch/patient openid fhirUser patient/Patient.read patient/ImagingStudy.read",
            "state": state_payload,
            "aud": iss
        }
        if launch:
            params["launch"] = launch

        return f"{config.authorization_endpoint}?{urlencode(params)}"

    async def exchange_code_with_state(self, code: str, state: str, redirect_uri: str) -> TokenEntity:
        """從 state 中取出 iss，動態偵測並完成 Code Exchange。"""
        # 解碼 state
        try:
            # 補足 base64 填充
            missing_padding = len(state) % 4
            if missing_padding:
                state += "=" * (4 - missing_padding)
            decoded_state = json.loads(base64.urlsafe_b64decode(state.encode()).decode())
            iss = decoded_state.get("iss")
        except Exception as e:
            raise ValueError(f"Invalid state parameter: {str(e)}")

        if not iss:
            raise ValueError("Missing iss in state")

        # 動態偵測 Token 端點
        config: DiscoveryConfig = await self._interface.discover_endpoints(iss)
        
        return await self._interface.get_access_token(code, redirect_uri, config.token_endpoint)

    def is_token_expired(self, access_token: str) -> TokenStatusEntity:
        """檢查權杖是否過期。"""
        is_expired = self._interface.is_token_expired(access_token)
        return TokenStatusEntity(is_expired=is_expired)

    async def refresh_token(self, refresh_token: str, token_endpoint: str) -> TokenEntity:
        """刷新權杖。"""
        return await self._interface.refresh_token(refresh_token, token_endpoint)
