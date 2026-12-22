from fastapi import APIRouter

from src.routers import health

router = APIRouter()
router.include_router(health.router)
