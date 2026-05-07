"""PulseAI API 接口测试"""

import io
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


# ── Fixtures ──────────────────────────────────────────────────

@pytest.fixture
def sample_xlsx_bytes() -> bytes:
    """生成模拟脉搏波 XLSX 文件的字节内容"""
    np.random.seed(42)
    sample_rate = 100
    duration = 10.0
    n = int(duration * sample_rate)
    t = np.linspace(0, duration, n)

    # 模拟脉搏波 (与 generate_pulse_data.py 相同模型)
    period = 60.0 / 72.0
    n_template = int(period * sample_rate)
    t_template = np.linspace(0, period, n_template, endpoint=False)
    systolic = 1.0 * np.exp(-((t_template - 0.25) ** 2) / (2 * 0.012**2))
    notch = -0.15 * np.exp(-((t_template - 0.40) ** 2) / (2 * 0.010**2))
    diastolic = 0.25 * np.exp(-((t_template - 0.50) ** 2) / (2 * 0.020**2))
    pulse_template = systolic + notch + diastolic

    repeated = np.tile(pulse_template, int(np.ceil(duration / period)) + 1)[:n]
    signal = repeated + 0.03 * np.random.randn(n) + 0.05 * np.sin(2 * np.pi * 0.2 * t)

    df = pd.DataFrame({"时间": np.round(t, 4), "压力值": np.round(signal, 6)})

    buffer = io.BytesIO()
    df.to_excel(buffer, index=False, engine="openpyxl")
    buffer.seek(0)
    return buffer.getvalue()


@pytest.fixture
def real_xlsx_path() -> Path:
    """返回项目中实际存在的 raw_pulse.xlsx 路径"""
    return Path(__file__).resolve().parent / "data" / "raw_pulse.xlsx"


# ── 测试用例 ──────────────────────────────────────────────────

def test_health_check():
    """根路由返回前端页面"""
    resp = client.get("/")
    assert resp.status_code == 200
    assert "PulseAI" in resp.text or "text/html" in resp.headers.get("content-type", "")


def test_analyze_success(sample_xlsx_bytes):
    """正常上传 XLSX 分析"""
    resp = client.post(
        "/api/v1/analyze",
        files={"file": ("pulse.xlsx", sample_xlsx_bytes, "application/octet-stream")},
        data={"sample_rate": "100"},
    )
    assert resp.status_code == 200

    body = resp.json()
    assert "heart_rate_bpm" in body
    assert "peak_count" in body
    assert "peaks" in body
    assert "waveform" in body
    assert "features" in body
    assert body["heart_rate_bpm"] > 0
    assert body["peak_count"] >= 2
    assert len(body["waveform"]["time"]) > 0


def test_analyze_real_file(real_xlsx_path):
    """使用真实 raw_pulse.xlsx 测试"""
    if not real_xlsx_path.exists():
        pytest.skip("raw_pulse.xlsx 不存在")

    with open(real_xlsx_path, "rb") as f:
        resp = client.post(
            "/api/v1/analyze",
            files={"file": ("raw_pulse.xlsx", f, "application/octet-stream")},
            data={"sample_rate": "100"},
        )
    assert resp.status_code == 200
    body = resp.json()
    assert 60 < body["heart_rate_bpm"] < 100


def test_analyze_wrong_extension():
    """上传非 XLSX 文件应报错"""
    resp = client.post(
        "/api/v1/analyze",
        files={"file": ("data.csv", b"hello,world", "text/csv")},
    )
    assert resp.status_code == 400
    assert "不支持" in resp.json()["detail"]


def test_analyze_invalid_xlsx():
    """上传损坏的 XLSX 文件应报错"""
    resp = client.post(
        "/api/v1/analyze",
        files={"file": ("bad.xlsx", b"not-a-real-xlsx", "application/octet-stream")},
    )
    assert resp.status_code == 400


def test_analyze_missing_columns():
    """上传缺少必要列的 XLSX 应报错"""
    df = pd.DataFrame({"col_a": [1, 2, 3], "col_b": [4, 5, 6]})
    buffer = io.BytesIO()
    df.to_excel(buffer, index=False, engine="openpyxl")
    buffer.seek(0)

    resp = client.post(
        "/api/v1/analyze",
        files={"file": ("no_cols.xlsx", buffer.getvalue(), "application/octet-stream")},
    )
    assert resp.status_code == 400
    assert "缺少必要列" in resp.json()["detail"]


def test_analyze_too_few_rows():
    """数据行数过少应报错"""
    df = pd.DataFrame({"时间": [0.0, 0.01], "压力值": [0.1, 0.2]})
    buffer = io.BytesIO()
    df.to_excel(buffer, index=False, engine="openpyxl")
    buffer.seek(0)

    resp = client.post(
        "/api/v1/analyze",
        files={"file": ("tiny.xlsx", buffer.getvalue(), "application/octet-stream")},
    )
    assert resp.status_code == 400
    assert "数据量过少" in resp.json()["detail"]
