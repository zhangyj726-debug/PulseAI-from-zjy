"""脉搏波信号处理模块

提供信号预处理、滤波、基线漂移校正等功能。
"""

import numpy as np
from scipy import signal
from scipy.ndimage import median_filter


class SignalProcessor:
    """脉搏波信号处理器"""

    def __init__(self, sample_rate: int = 500):
        """
        Args:
            sample_rate: 采样率 (Hz)，默认 500Hz
        """
        self.sample_rate = sample_rate

    def preprocess(self, raw_signal: np.ndarray) -> np.ndarray:
        """信号预处理流水线

        1. 去除基线漂移
        2. 带通滤波 (0.5Hz - 40Hz)
        3. 平滑降噪
        """
        sig = self._remove_baseline(raw_signal)
        sig = self._bandpass_filter(sig, lowcut=0.5, highcut=40.0)
        sig = self._smooth(sig, window_size=5)
        return sig

    def _remove_baseline(self, sig: np.ndarray) -> np.ndarray:
        """中值滤波去除基线漂移"""
        baseline = median_filter(sig, size=self.sample_rate)
        return sig - baseline

    def _bandpass_filter(
        self, sig: np.ndarray, lowcut: float, highcut: float
    ) -> np.ndarray:
        """Butterworth 带通滤波器"""
        nyquist = 0.5 * self.sample_rate
        b, a = signal.butter(
            4,
            [lowcut / nyquist, highcut / nyquist],
            btype="band",
        )
        return signal.filtfilt(b, a, sig)

    def _smooth(self, sig: np.ndarray, window_size: int = 5) -> np.ndarray:
        """移动平均平滑"""
        kernel = np.ones(window_size) / window_size
        return np.convolve(sig, kernel, mode="same")
