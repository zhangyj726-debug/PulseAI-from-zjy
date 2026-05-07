"""脉搏波分析服务

集成信号预处理、波峰检测、心率计算、特征提取。
"""

import numpy as np
from scipy.ndimage import median_filter
from scipy.signal import find_peaks


class PulseAnalyzer:
    """脉搏波分析器 — 集成 vibe_check 核心逻辑"""

    def __init__(self, sample_rate: int = 100):
        self.sample_rate = sample_rate

    def analyze(self, df: "pd.DataFrame") -> dict:
        """完整分析流水线: 滤波 → 找峰 → 计算心率 → 提取特征"""
        pressure = df["压力值"].values.astype(float)
        time_arr = df["时间"].values.astype(float)

        # 1. 滤波预处理
        filtered = self._filter_signal(pressure)

        # 2. 波峰检测
        peak_indices = self._detect_peaks(filtered)

        # 3. 心率计算
        heart_rate = self._compute_heart_rate(peak_indices)

        # 4. 波形特征
        features = self._extract_features(filtered, peak_indices)

        # 5. 组装结果
        peak_times = time_arr[peak_indices].tolist()
        peak_values = filtered[peak_indices].tolist()

        # 6. 降采样波形 (前端绘图用，最多 500 点)
        step = max(1, len(time_arr) // 500)
        waveform_time = time_arr[::step].tolist()
        waveform_pressure = filtered[::step].tolist()

        return {
            "heart_rate_bpm": round(heart_rate, 1),
            "peak_count": len(peak_indices),
            "sample_rate": self.sample_rate,
            "duration_s": round(float(time_arr[-1] - time_arr[0]), 2),
            "sample_count": len(df),
            "peaks": {
                "time": [round(t, 4) for t in peak_times],
                "pressure": [round(float(v), 4) for v in peak_values],
            },
            "waveform": {
                "time": [round(t, 4) for t in waveform_time],
                "pressure": [round(float(v), 4) for v in waveform_pressure],
            },
            "features": features,
        }

    # ── 内部方法 ─────────────────────────────────────────────

    def _filter_signal(self, sig: np.ndarray) -> np.ndarray:
        """信号滤波: 基线校正 + 带通滤波 + 平滑"""
        # 基线漂移去除 (中值滤波)
        if len(sig) > self.sample_rate:
            baseline = median_filter(sig, size=self.sample_rate)
            sig = sig - baseline

        # 带通滤波 0.5–40Hz (Butterworth)
        from scipy.signal import butter, filtfilt

        nyquist = 0.5 * self.sample_rate
        low = 0.5 / nyquist
        high = min(40.0 / nyquist, 0.99)
        if high > low:
            b, a = butter(4, [low, high], btype="band")
            sig = filtfilt(b, a, sig)

        # 移动平均平滑
        kernel = np.ones(5) / 5
        sig = np.convolve(sig, kernel, mode="same")

        return sig

    def _detect_peaks(self, sig: np.ndarray) -> np.ndarray:
        """波峰检测 — 与 vibe_check 逻辑一致"""
        min_distance = int(self.sample_rate * 60.0 / 180.0)
        peaks, _ = find_peaks(
            sig,
            distance=max(min_distance, 1),
            prominence=0.3,
            height=0.15,
        )
        return peaks

    def _compute_heart_rate(self, peaks: np.ndarray) -> float:
        """根据波峰间距计算平均心率"""
        if len(peaks) < 2:
            return 0.0
        intervals = np.diff(peaks) / self.sample_rate
        return float(60.0 / np.mean(intervals))

    def _extract_features(self, sig: np.ndarray, peaks: np.ndarray) -> dict:
        """提取波形统计特征"""
        if len(peaks) == 0:
            return {}

        amplitudes = sig[peaks]
        return {
            "amplitude_mean": round(float(np.mean(amplitudes)), 4),
            "amplitude_std": round(float(np.std(amplitudes)), 4),
            "amplitude_max": round(float(np.max(amplitudes)), 4),
            "amplitude_min": round(float(np.min(amplitudes)), 4),
            "signal_mean": round(float(np.mean(sig)), 4),
            "signal_std": round(float(np.std(sig)), 4),
        }
