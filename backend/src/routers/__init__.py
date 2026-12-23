from fastapi import APIRouter

from src.routers import health
from src.routers.v1 import router as api_v1_router

router = APIRouter()
router.include_router(health.router)
router.include_router(api_v1_router)
