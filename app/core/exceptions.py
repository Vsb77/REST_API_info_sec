from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.services.incident import IncidentServiceError

_SERVICE_CODES = {
    "INCIDENT_NOT_FOUND": status.HTTP_404_NOT_FOUND,
    "INVALID_STATUS_TRANSITION": status.HTTP_409_CONFLICT,
    "ACCESS_DENIED": status.HTTP_403_FORBIDDEN,
    "VALIDATION_ERROR": status.HTTP_400_BAD_REQUEST,
    "DELETE_ERROR": status.HTTP_400_BAD_REQUEST,
}

_HTTP_CODES = {
    400: "BAD_REQUEST", 401: "UNAUTHORIZED", 403: "FORBIDDEN", 404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED", 409: "CONFLICT",
}


async def incident_service_error_handler(request: Request, exc: IncidentServiceError):
    code = _SERVICE_CODES.get(exc.code, status.HTTP_500_INTERNAL_SERVER_ERROR)
    return JSONResponse(status_code=code, content={"code": exc.code, "message": exc.message})


async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """Все HTTP-ошибки (401, 403, 404, 409...) в том же формате {code, message}."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": _HTTP_CODES.get(exc.status_code, "HTTP_ERROR"), "message": str(exc.detail)},
        headers=getattr(exc, "headers", None),
    )


async def validation_error_handler(request: Request, exc: RequestValidationError):
    """400 с перечнем полей; значения, которые прислал клиент, в ответ не попадают."""
    details = [{"field": ".".join(str(p) for p in e["loc"][1:]) or str(e["loc"][0]), "message": e["msg"]}
               for e in exc.errors()]
    return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST,
                        content={"code": "VALIDATION_ERROR", "message": "Ошибка валидации входных данных",
                                 "details": details})
