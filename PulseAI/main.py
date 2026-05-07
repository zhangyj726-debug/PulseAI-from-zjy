"""PulseAI - 中医脉搏波分析系统 FastAPI 应用"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

app = FastAPI(
    title="PulseAI API",
    description="中医脉搏波分析系统 - 自动滤波、波峰识别、心率计算",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from api.routes import router

app.include_router(router, prefix="/api/v1")

# ── 前端静态文件服务 ──────────────────────────────────────
WEB_DIR = Path(__file__).resolve().parent / "web"


@app.get("/", include_in_schema=False)
def serve_index():
    """提供前端首页"""
    return FileResponse(WEB_DIR / "index.html")


app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")
