class AppBaseException(Exception):
    """所有應用程式自訂例外的基底類別。"""
    pass


class EntityNotFoundException(AppBaseException):
    """當請求的資源（如病人資料）不存在時拋出。"""
    pass


class BusinessRuleViolationException(AppBaseException):
    """當業務邏輯規則被違反時拋出。"""
    pass


class ExternalServiceException(AppBaseException):
    """當與外部服務（如 FHIR Server）溝通失敗時拋出。"""
    pass