from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.exceptions import DBMSException
from app.core.logger import get_logger

logger = get_logger(__name__)


# handles all custom business exceptions raised by services
async def dbms_exception_handler(
    request: Request, exc: DBMSException
) -> JSONResponse:
    logger.warning(f"business error on {request.url.path} status={exc.status_code} msg={exc.message}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.__class__.__name__,
            "message": exc.message,
            "path": str(request.url.path),
        },
    )


# handles pydantic request validation errors in the same format
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={
            "error": "ValidationError",
            "message": "invalid request data",
            "details": exc.errors(),
            "path": str(request.url.path),
        },
    )


# catches unexpected technical errors and hides internal details from the client
async def generic_exception_handler(
    request: Request, exc: Exception
) -> JSONResponse:
    logger.exception(f"unexpected technical error on {request.url.path}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "InternalServerError",
            "message": "an internal server error occurred",
            "path": str(request.url.path),
        },
    )


# registers all global handlers on the fastapi app
def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(DBMSException, dbms_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, generic_exception_handler)
