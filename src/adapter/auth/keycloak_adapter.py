from src.domain.entities.auth import TokenEntity
from src.domain.usecases.auth.interface.auth_interface import IAuthInterface
from src.infrastructure.external.auth.keycloak_client import KeycloakClient


class KeycloakAuthAdapter(IAuthInterface):
    def __init__(self, client: KeycloakClient):
        self._client = client

    async def get_access_token(self, auth_code: str, redirect_uri: str) -> TokenEntity:
        payload = {
            "client_id": self._client.client_id,
            "client_secret": self._client.client_secret,
            "grant_type": "authorization_code",
            "code": auth_code,
            "redirect_uri": redirect_uri,
        }
        data = await self._client.fetch_token(payload)
        return TokenEntity(access_token=data.get("access_token"), refresh_token=data.get("refresh_token"))

    async def refresh_token(self, refresh_token: str) -> TokenEntity:
        payload = {
            "client_id": self._client.client_id,
            "client_secret": self._client.client_secret,
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
        }
        data = await self._client.fetch_token(payload)
        return TokenEntity(access_token=data.get("access_token"), refresh_token=data.get("refresh_token"))

    def is_token_expired(self, access_token: str) -> bool:
        return self._client.decode_and_check_expiry(access_token)