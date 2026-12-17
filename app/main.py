from fastapi import FastAPI

from app.core.config import settings
from app.core.exception_handlers import register_exception_handlers
from app.core.logger import get_logger
from app.modules.accounts.router import router as accounts_router
from app.modules.assignments.router import router as assignments_router
from app.modules.transactions.router import router as transactions_router
from app.modules.users.router import router as users_router

logger = get_logger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    description="Digital Banking Management System API for FinBank Solutions",
    version="0.1.0",
)

# register centralized error handlers
register_exception_handlers(app)

# plug in all feature routers
app.include_router(users_router)
app.include_router(assignments_router)
app.include_router(accounts_router)
app.include_router(transactions_router)


# simple health check endpoint
@app.get("/", tags=["Health"], summary="API health check")
def health_check():
    return {"status": "ok", "app": settings.APP_NAME}


logger.info(f"{settings.APP_NAME} initialized")
