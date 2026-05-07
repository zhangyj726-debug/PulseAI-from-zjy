"""特征提取器测试"""

import numpy as np
import pytest
from core.feature_extractor import FeatureExtractor


@pytest.fixture
def extractor():
    return FeatureExtractor()


@pytest.fixture
def sample_signal():
    t = np.linspace(0, 5, 2500)
    sig = np.sin(2 * np.pi * 1.2 * t) + 0.5 * np.sin(2 * np.pi * 2.4 * t)
    return sig


def test_time_domain_features(extractor, sample_signal):
    """时域特征提取正常"""
    features = extractor.extract_time_domain(sample_signal)
    assert "heart_rate" in features
    assert features["heart_rate"] > 0


def test_frequency_domain_features(extractor, sample_signal):
    """频域特征提取正常"""
    features = extractor.extract_frequency_domain(sample_signal)
    assert "lf_power" in features
    assert "hf_power" in features
    assert "lf_hf_ratio" in features


def test_pulse_features(extractor, sample_signal):
    """中医脉象特征提取正常"""
    features = extractor.extract_pulse_features(sample_signal)
    assert "fuchen_index" in features
    assert "chishu_index" in features
    assert "xushi_index" in features
    assert "huase_index" in features
