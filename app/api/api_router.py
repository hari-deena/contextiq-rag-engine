from fastapi import APIRouter

from app.api.routes.upload import router as upload_router

from app.api.routes.question import router as question_router

from app.api.routes.health import router as health_router

api_router = APIRouter()

api_router.include_router(
    upload_router,
    tags=["Upload"]
)

api_router.include_router(
    question_router,
    tags=["Question"]
)

api_router.include_router(
    health_router,
    tags=["Health"]
)