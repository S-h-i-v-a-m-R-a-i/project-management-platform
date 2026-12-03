import logging
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import SQLAlchemyError
from app.core.config import settings
from app.core.exceptions import AppError, error_response, validation_exception_handler
from app.routers import auth, projects, tasks, dashboard

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("arth")

application = FastAPI(title="ARTH Project Management API", version="1.0.0")
app = application

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_exception_handler(AppError, error_response)
app.add_exception_handler(RequestValidationError, validation_exception_handler)


@app.exception_handler(SQLAlchemyError)
async def database_exception_handler(request, exc):
    logger.exception("Database error")
    return error_response(request, AppError(500, "A database error occurred"))


@app.exception_handler(Exception)
async def unexpected_exception_handler(request, exc):
    logger.exception("Unexpected application error")
    return error_response(request, AppError(500, "Internal server error"))


app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(tasks.router)
app.include_router(dashboard.router)


@app.get("/api/health")
def health():
    return {"success": True, "message": "API is healthy", "data": {"status": "ok"}}
