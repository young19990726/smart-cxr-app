import os

from dotenv import load_dotenv
from functools import lru_cache


class Settings:
    def __init__(self):
        load_dotenv(".env")

        self.VERSION: str = "1.0.0-hexagonal"
        self.BASE_PATH: str = "https://ailab.ndmctsgh.edu.tw/aiot_devteam/s/312fc3c9ab5a726c70f2f/p/f26fcb14/"
        self.BASE_PREFIX: str = "/api/v1"

        # FastAPI 
        self.FASTAPI_PORT = int(os.getenv("FASTAPI_PORT", 8030))
        self.WORKER_COUNT = int(os.getenv("WORKER_COUNT", 3))
        self.SERVICE_DEBUG = os.getenv("SERVICE_DEBUG", "true").lower() == "true"
    
        # AICXR
        self.FEATURE_URL: str = os.getenv("FEATURE_URL", 'https://aiotservice.ndmctsgh.edu.tw/PASTER/api/v1/feature-extraction/cxr/image')
        self.PREDICT_URL: str = os.getenv("PREDICT_URL", 'https://aiotservice.ndmctsgh.edu.tw/PASTER/api/v1/linear-probe/models/all')
        self.FEATURE_AUTH_USERNAME: str = os.getenv("FEATURE_AUTH_USERNAME", 'aaronlin')
        self.FEATURE_AUTH_PASSWORD: int = os.getenv("FEATURE_AUTH_PASSWORD", 18305)
        self.PREDICT_AUTH: str = os.getenv("PREDICT_AUTH", 'Basic ZGV2OmRldjEyMzQ1')
    
        # AIECG
        self.ECG_API_URL: str = os.getenv("ECG_API_URL", 'http://192.192.91.111:30005')
        self.ECG_API_TOKEN: str = os.getenv("ECG_API_TOKEN", 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NDkyMjg2NTcsImV4cCI6MjA2NDU4ODY1NywicHJvZmlsZSI6e30sInN1YiI6ImRldiIsImF1ZCI6WyJ0c2doLmFpLWVjZyJdLCJpc3MiOiJ0c2doLmRtYyJ9.7RN6moYejsWQfg2Fn0OZ2lrLBWsbNDwRvckgExrazV4')

        # FHIR
        self.CLIENT_ID: str = os.getenv("CLIENT_ID", 'aiot_client')
        self.CLIENT_SECRET: str = os.getenv("CLIENT_SECRET", '91uprmsoAj5iBNMFIkn5dEWOLgCnrCi4')
        self.KEYCLOAK_URL: str = os.getenv("KEYCLOAK_URL", 'http://192.192.91.108:8081')
        self.REALM_NAME: str = os.getenv("REALM_NAME", 'aiot_fhir')
        self.FHIR_BASE_URL: str = os.getenv("FHIR_BASE_URL", 'http://192.192.91.108:9091/fhir/')
        self.CDC_FHIR_BASE_URL: str = os.getenv("CDC_FHIR_BASE_URL", 'https://thas.mohw.gov.tw/v/r4/fhir')


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()