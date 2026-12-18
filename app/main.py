import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.routes import auth, incidents
from app.core.exceptions import http_exception_handler, incident_service_error_handler, validation_error_handler
from app.services.incident import IncidentServiceError

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("incident_api")

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application startup"); yield
    logger.info("Application shutdown")

app = FastAPI(title="Incident API", description="REST API подсистемы регистрации инцидентов ИБ",
              version="0.1.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])
app.add_exception_handler(IncidentServiceError, incident_service_error_handler)
app.add_exception_handler(RequestValidationError, validation_error_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)

@app.exception_handler(Exception)
async def generic_error_handler(request: Request, exc: Exception):
    logger.exception("Unhandled exception")
    return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                        content={"code": "INTERNAL_ERROR", "message": "Внутренняя ошибка сервера"})

app.include_router(auth.router)
app.include_router(incidents.router)

@app.get("/health")
def health_check():
    return {"status": "ok"}
