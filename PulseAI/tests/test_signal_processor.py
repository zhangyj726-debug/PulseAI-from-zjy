"""信号处理器测试"""

import numpy as np
import pytest
from core.signal_processor import SignalProcessor


@pytest.fixture
def processor():
    return SignalProcessor(sample_rate=500)


@pytest.fixture
def sample_signal():
    """生成模拟脉搏波信号 (正弦叠加)"""
    t = np.linspace(0, 5, 2500)
    sig = (
        np.sin(2 * np.pi * 1.2 * t)  # 基频 ~72bpm
        + 0.5 * np.sin(2 * np.pi * 2.4 * t)  # 二次谐波
        + 0.1 * np.random.randn(len(t))  # 噪声
    )
    return sig


def test_preprocess_returns_same_length(processor, sample_signal):
    """预处理后信号长度不变"""
    result = processor.preprocess(sample_signal)
    assert len(result) == len(sample_signal)


def test_remove_baseline(processor, sample_signal):
    """基线漂移去除后均值接近零"""
    result = processor._remove_baseline(sample_signal)
    assert abs(np.mean(result)) < 0.5


def test_bandpass_filter(processor, sample_signal):
    """带通滤波后信号范围合理"""
    result = processor._bandpass_filter(sample_signal, 0.5, 40.0)
    assert not np.any(np.isnan(result))
    assert len(result) == len(sample_signal)
