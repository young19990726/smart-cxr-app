from abc import ABC, abstractmethod
from typing import Dict, Optional

from src.domain.entities.auth import DiscoveryConfig, TokenEntity


class IAuthInterface(ABC):
    @abstractmethod
    async def discover_endpoints(self, iss: str) -> DiscoveryConfig:
        """從 FHIR Server 的 iss URL 動態偵測認證端點。"""
        pass

    @abstractmethod
    async def get_access_token(self, code: str, redirect_uri: str, token_endpoint: str) -> TokenEntity:
        """完成 OAuth2 Code Exchange。"""
        pass
    
    @abstractmethod
    def is_token_expired(self, access_token: str) -> bool:
        """檢查權杖是否過期。"""
        pass

    @abstractmethod
    async def refresh_token(self, refresh_token: str, token_endpoint: str) -> TokenEntity:
        """使用 Refresh Token 更新權杖。"""
        pass
