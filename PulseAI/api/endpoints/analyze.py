"""脉搏波分析 API 接口"""

import io
import tempfile
from typing import Optional

import numpy as np
import pandas as pd
from fastapi import APIRouter, File, HTTPException, UploadFile
from scipy.signal import find_peaks

from services.analyzer import PulseAnalyzer

router = APIRouter()


@router.post("/analyze", summary="分析脉搏波 XLSX 数据", tags=["analyze"])
async def analyze_pulse(
    file: UploadFile = File(..., description="脉搏波 XLSX 文件，需包含'时间'和'压力值'列"),
    sample_rate: int = 100,
):
    """上传 XLSX 脉搏波数据，自动滤波 → 找波峰 → 计算心率，返回 JSON 分析结果"""

    # ── 1. 校验文件格式 ──────────────────────────────────────
    if not file.filename:
        raise HTTPException(status_code=400, detail="缺少文件名")

    ext = file.filename.rsplit(".", 1)[-1].lower()
    if ext not in ("xlsx", "xls"):
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件格式: .{ext}，请上传 .xlsx 或 .xls 文件",
        )

    # ── 2. 读取文件内容 ──────────────────────────────────────
    try:
        contents = await file.read()
        df = pd.read_excel(io.BytesIO(contents), engine="openpyxl")
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"文件读取失败: {str(e)}，请确认是有效的 XLSX 文件",
        )

    # ── 3. 校验数据列 ────────────────────────────────────────
    required_cols = {"时间", "压力值"}
    missing = required_cols - set(df.columns)
    if missing:
        raise HTTPException(
            status_code=400,
            detail=f"缺少必要列: {missing}，文件需包含'时间'和'压力值'两列",
        )

    if len(df) < 10:
        raise HTTPException(status_code=400, detail="数据量过少，至少需要 10 个采样点")

    # ── 4. 执行分析 ──────────────────────────────────────────
    try:
        analyzer = PulseAnalyzer(sample_rate=sample_rate)
        result = analyzer.analyze(df)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"分析过程出错: {str(e)}",
        )

    return result
