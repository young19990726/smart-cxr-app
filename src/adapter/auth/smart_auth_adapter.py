from src.domain.entities.auth import DiscoveryConfig, TokenEntity
from src.domain.usecases.auth.interface.auth_interface import IAuthInterface
from src.infrastructure.external.auth.smart_auth_client import SmartAuthClient


class SmartAuthAdapter(IAuthInterface):
    """SMART on FHIR 適配器。"""

    def __init__(self, client: SmartAuthClient):
        self._client = client

    async def discover_endpoints(self, iss: str) -> DiscoveryConfig:
        data = await self._client.fetch_discovery_config(iss)
        return DiscoveryConfig(
            authorization_endpoint=data.get("authorize"),
            token_endpoint=data.get("token")
        )

    async def get_access_token(self, code: str, redirect_uri: str, token_endpoint: str) -> TokenEntity:
        payload = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": redirect_uri,
            "client_id": self._client.client_id
        }
        data = await self._client.fetch_token(token_endpoint, payload)
        return TokenEntity(
            access_token=data.get("access_token"),
            refresh_token=data.get("refresh_token"),
            patient=data.get("patient")
        )

    async def refresh_token(self, refresh_token: str, token_endpoint: str) -> TokenEntity:
        payload = {
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
            "client_id": self._client.client_id
        }
        data = await self._client.fetch_token(token_endpoint, payload)
        return TokenEntity(
            access_token=data.get("access_token"),
            refresh_token=data.get("refresh_token"),
            patient=data.get("patient")
        )

    def is_token_expired(self, access_token: str) -> bool:
        return self._client.decode_and_check_expiry(access_token)
