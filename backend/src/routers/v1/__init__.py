from fastapi import APIRouter

from src.routers.v1 import analytics, expenses, purchases, reports, returns, sales

router = APIRouter(prefix='/api/v1')
router.include_router(purchases.router)
router.include_router(sales.router)
router.include_router(returns.router)
router.include_router(expenses.router)
router.include_router(analytics.router)
router.include_router(reports.router)
