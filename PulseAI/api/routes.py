"""API 路由注册"""

from fastapi import APIRouter
from api.endpoints import analyze

router = APIRouter()
router.include_router(analyze.router)
