from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError


class AppError(Exception):
    def __init__(self, status_code: int, message: str, details=None):
        super().__init__(message)
        self.status_code = status_code
        self.message = message
        self.details = details


def error_response(request: Request, exc: Exception):
    status = getattr(exc, "status_code", 500)
    message = getattr(exc, "message", "Internal server error")
    details = getattr(exc, "details", None)
    return JSONResponse(
        status_code=status,
        content={"success": False, "message": message, "details": details},
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"success": False, "message": "Validation failed", "details": exc.errors()},
    )
