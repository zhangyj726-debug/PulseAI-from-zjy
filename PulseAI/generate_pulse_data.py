"""生成模拟中医脉搏波数据集

模拟真实脉搏波形，包含：
- 收缩期主波 (大峰值)
- 重搏波切迹 (dicrotic notch)
- 舒张期小峰值 (dicrotic wave)
- 生理噪声 + 基线漂移
"""

import numpy as np
import pandas as pd


def generate_single_pulse(t_pulse: np.ndarray) -> np.ndarray:
    """生成单个脉搏周期波形

    使用高斯函数叠加模拟：
    - 收缩期主波: 窄而高的正波
    - 重搏波切迹: 主波后的小凹
    - 舒张期小波: 宽而低的正波
    """
    # 收缩期主波 — 峰值在 ~25% 处
    systolic = 1.0 * np.exp(-((t_pulse - 0.25) ** 2) / (2 * 0.012**2))

    # 重搏波切迹 — 主波后的凹谷
    notch = -0.15 * np.exp(-((t_pulse - 0.40) ** 2) / (2 * 0.010**2))

    # 舒张期小波 — 切迹后的低峰
    diastolic = 0.25 * np.exp(-((t_pulse - 0.50) ** 2) / (2 * 0.020**2))

    return systolic + notch + diastolic


def generate_pulse_wave(
    duration: float = 10.0,
    sample_rate: int = 100,
    heart_rate: float = 72.0,
    noise_level: float = 0.03,
    drift_amplitude: float = 0.05,
) -> pd.DataFrame:
    """生成模拟脉搏波数据集

    Args:
        duration: 记录时长 (秒)
        sample_rate: 采样率 (Hz)
        heart_rate: 心率 (bpm)
        noise_level: 生理噪声幅度
        drift_amplitude: 基线漂移幅度

    Returns:
        包含 '时间' 和 '压力值' 两列的 DataFrame
    """
    n_samples = int(duration * sample_rate)
    t = np.linspace(0, duration, n_samples)

    # 单个脉搏周期时长
    period = 60.0 / heart_rate  # 秒

    # 生成单个脉搏模板 (归一化到 [0, period])
    n_template = int(period * sample_rate)
    t_template = np.linspace(0, period, n_template, endpoint=False)
    pulse_template = generate_single_pulse(t_template)

    # 重复脉搏模板覆盖整个时长
    n_cycles = int(np.ceil(duration / period)) + 1
    repeated = np.tile(pulse_template, n_cycles)[:n_samples]

    # 添加生理噪声 (高斯白噪声)
    noise = noise_level * np.random.randn(n_samples)

    # 添加基线漂移 (低频正弦，模拟呼吸影响 ~0.2Hz)
    drift = drift_amplitude * np.sin(2 * np.pi * 0.2 * t)

    # 合成最终信号
    signal = repeated + noise + drift

    df = pd.DataFrame({"时间": np.round(t, 4), "压力值": np.round(signal, 6)})
    return df


if __name__ == "__main__":
    np.random.seed(42)

    df = generate_pulse_wave(duration=10.0, sample_rate=100, heart_rate=72.0)

    from pathlib import Path
    script_dir = Path(__file__).resolve().parent
    output_path = script_dir / "data" / "raw_pulse.xlsx"
    df.to_excel(output_path, index=False, engine="openpyxl")

    print(f"数据集已保存: {output_path}")
    print(f"采样点数: {len(df)}")
    print(f"时间范围: {df['时间'].iloc[0]:.2f}s ~ {df['时间'].iloc[-1]:.2f}s")
    print(df.head(10))
