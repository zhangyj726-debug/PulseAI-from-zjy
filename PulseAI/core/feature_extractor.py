"""脉搏波特征提取模块

提取时域、频域及中医脉象特征。
"""

import numpy as np
from scipy.fft import fft
from scipy.signal import find_peaks


class FeatureExtractor:
    """脉搏波特征提取器"""

    def extract_time_domain(self, sig: np.ndarray, sample_rate: int = 500) -> dict:
        """提取时域特征

        Returns:
            包含主波高度、重搏波高度、脉动周期等特征的字典
        """
        peaks, properties = find_peaks(sig, distance=sample_rate * 0.4, height=0.3)

        if len(peaks) < 2:
            return {}

        periods = np.diff(peaks) / sample_rate
        amplitudes = sig[peaks]

        return {
            "mean_period": float(np.mean(periods)),
            "mean_amplitude": float(np.mean(amplitudes)),
            "heart_rate": float(60.0 / np.mean(periods)),
            "peak_count": len(peaks),
        }

    def extract_frequency_domain(self, sig: np.ndarray, sample_rate: int = 500) -> dict:
        """提取频域特征 (功率谱密度)"""
        n = len(sig)
        freqs = np.fft.fftfreq(n, d=1.0 / sample_rate)
        spectrum = np.abs(fft(sig))[: n // 2]
        freqs = freqs[: n // 2]

        # 划分频段
        vlf_mask = (freqs >= 0.0033) & (freqs < 0.04)
        lf_mask = (freqs >= 0.04) & (freqs < 0.15)
        hf_mask = (freqs >= 0.15) & (freqs < 0.4)

        return {
            "vlf_power": float(np.sum(spectrum[vlf_mask] ** 2)),
            "lf_power": float(np.sum(spectrum[lf_mask] ** 2)),
            "hf_power": float(np.sum(spectrum[hf_mask] ** 2)),
            "lf_hf_ratio": float(
                np.sum(spectrum[lf_mask] ** 2)
                / (np.sum(spectrum[hf_mask] ** 2) + 1e-8)
            ),
        }

    def extract_pulse_features(self, sig: np.ndarray, sample_rate: int = 500) -> dict:
        """提取中医脉象特征 (浮沉/迟数/虚实/滑涩)

        Returns:
            映射到中医脉象分类的特征指标
        """
        time_features = self.extract_time_domain(sig, sample_rate)
        freq_features = self.extract_frequency_domain(sig, sample_rate)

        amplitude = time_features.get("mean_amplitude", 0)
        heart_rate = time_features.get("heart_rate", 72)
        lf_hf = freq_features.get("lf_hf_ratio", 1.0)

        return {
            # 浮脉/沉脉: 主波幅值
            "fuchen_index": float(amplitude),
            # 迟脉/数脉: 心率
            "chishu_index": float(heart_rate),
            # 虚脉/实脉: 频谱能量
            "xushi_index": float(
                freq_features.get("vlf_power", 0)
                + freq_features.get("lf_power", 0)
                + freq_features.get("hf_power", 0)
            ),
            # 滑脉/涩脉: LF/HF 比值
            "huase_index": float(lf_hf),
        }
