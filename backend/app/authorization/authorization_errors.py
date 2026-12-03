from app.core.exceptions import AppError


def forbidden(message: str = "You are not allowed to perform this action") -> AppError:
    return AppError(403, message)
