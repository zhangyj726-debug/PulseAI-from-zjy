"""PulseAI 脉搏波高级分析脚本

读取 raw_pulse.xlsx，自动识别波峰，绘制科技感分析图表。
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib as mpl
from pathlib import Path
from scipy.signal import find_peaks

# ── 中文字体配置 (Windows 优先微软雅黑) ──────────────────────
mpl.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
mpl.rcParams["axes.unicode_minus"] = False

# ── 全局绘图风格：暗色科技风 ──────────────────────────────────
plt.style.use("dark_background")

ACCENT_BLUE = "#00D4FF"
ACCENT_RED = "#FF4C6A"
GRID_COLOR = "#1E2A3A"
TEXT_COLOR = "#C8D6E5"
BG_COLOR = "#0A0E17"
TITLE_COLOR = "#FFFFFF"


def load_pulse_data(xlsx_path: str) -> pd.DataFrame:
    """从 XLSX 文件读取脉搏波数据"""
    df = pd.read_excel(xlsx_path, engine="openpyxl")
    return df


def detect_peaks(
    pressure: np.ndarray,
    sample_rate: int = 100,
    min_heart_rate: float = 40.0,
) -> np.ndarray:
    """自动识别收缩期主波波峰

    Args:
        pressure: 压力信号数组
        sample_rate: 采样率 (Hz)
        min_heart_rate: 最低预期心率 (bpm)，用于计算最小峰间距

    Returns:
        波峰索引数组
    """
    # 最小峰间距 = 60/最高可能心率 的采样点数
    # 用 40bpm 作为下限 → 最大周期 1.5s → 最小距离 150 点 (100Hz)
    # 但为排除舒张期小波干扰，距离应基于主波周期
    # 72bpm → 周期 ~0.83s → 83 点，设最小距离为 60% 周期
    min_distance = int(sample_rate * 60.0 / 180.0)  # 对应 180bpm 的间距

    # prominence 过滤掉幅度过小的伪峰 (如舒张期小波、噪声)
    peaks, properties = find_peaks(
        pressure,
        distance=min_distance,
        prominence=0.3,   # 主波幅值 ~1.0，设 0.3 可排除小波
        height=0.15,      # 基线偏移约 ±0.05，设 0.15 安全阈值
    )
    return peaks


def compute_heart_rate(peaks: np.ndarray, sample_rate: int = 100) -> float:
    """根据波峰间距计算平均心率"""
    if len(peaks) < 2:
        return 0.0
    intervals = np.diff(peaks) / sample_rate  # 秒
    return 60.0 / np.mean(intervals)


def plot_pulse_analysis(
    df: pd.DataFrame,
    peaks: np.ndarray,
    heart_rate: float,
    save_path: str | None = None,
):
    """绘制科技感脉搏波分析图表"""

    time = df["时间"].values
    pressure = df["压力值"].values

    fig, ax = plt.subplots(figsize=(16, 6), facecolor=BG_COLOR)
    ax.set_facecolor(BG_COLOR)

    # ── 原始波形 ────────────────────────────────────────────
    ax.plot(
        time, pressure,
        color=ACCENT_BLUE, linewidth=1.2, alpha=0.9,
        label="原始波形",
    )

    # ── 波峰标记 ────────────────────────────────────────────
    ax.scatter(
        time[peaks], pressure[peaks],
        color=ACCENT_RED, s=80, marker="x", linewidths=2.2, zorder=5,
        label=f"识别波峰 ({len(peaks)}个)",
    )

    # ── 峰间连线 (可视化周期) ────────────────────────────────
    ax.plot(
        time[peaks], pressure[peaks],
        color=ACCENT_RED, linewidth=0.6, alpha=0.3, linestyle="--",
    )

    # ── 网格 ─────────────────────────────────────────────────
    ax.grid(True, color=GRID_COLOR, linewidth=0.5, alpha=0.7)
    ax.set_axisbelow(True)

    # ── 标题 & 标签 ─────────────────────────────────────────
    ax.set_title(
        "PulseAI  ·  中医脉搏波分析",
        fontsize=20, fontweight="bold", color=TITLE_COLOR,
        pad=20, fontfamily="sans-serif",
    )
    ax.set_xlabel("时间 (s)", fontsize=13, color=TEXT_COLOR, labelpad=10)
    ax.set_ylabel("压力值", fontsize=13, color=TEXT_COLOR, labelpad=10)
    ax.tick_params(colors=TEXT_COLOR, labelsize=10)

    # ── 顶部信息栏 ──────────────────────────────────────────
    info_text = (
        f"平均心率: {heart_rate:.1f} BPM   |   "
        f"检测波峰: {len(peaks)}   |   "
        f"采样率: 100 Hz"
    )
    fig.text(
        0.5, 0.95, info_text,
        ha="center", va="top",
        fontsize=14, fontweight="bold",
        color=ACCENT_BLUE,
        fontfamily="Microsoft YaHei",
        bbox=dict(
            boxstyle="round,pad=0.5",
            facecolor="#0D1B2A",
            edgecolor=ACCENT_BLUE,
            linewidth=1.5,
            alpha=0.9,
        ),
    )

    # ── 图例 ────────────────────────────────────────────────
    legend = ax.legend(
        loc="upper right", fontsize=11,
        facecolor="#0D1B2A", edgecolor="#1E3A5F",
        labelcolor=TEXT_COLOR,
    )
    legend.get_frame().set_alpha(0.85)

    # ── 边框 ────────────────────────────────────────────────
    for spine in ax.spines.values():
        spine.set_color("#1E3A5F")
        spine.set_linewidth(0.8)

    plt.tight_layout(rect=[0, 0, 1, 0.93])

    if save_path:
        fig.savefig(save_path, dpi=180, facecolor=BG_COLOR, bbox_inches="tight")
        print(f"图表已保存: {save_path}")

    plt.show()


def main():
    script_dir = Path(__file__).resolve().parent
    data_path = script_dir / "data" / "raw_pulse.xlsx"

    print("=" * 50)
    print("  PulseAI 脉搏波分析  vibe_check")
    print("=" * 50)

    # 1. 读取数据
    df = load_pulse_data(str(data_path))
    print(f"  数据加载完成: {len(df)} 个采样点")

    pressure = df["压力值"].values.astype(float)

    # 2. 检测波峰
    peaks = detect_peaks(pressure, sample_rate=100)
    print(f"  识别波峰数: {len(peaks)}")

    # 3. 计算心率
    hr = compute_heart_rate(peaks, sample_rate=100)
    print(f"  平均心率: {hr:.1f} BPM")

    # 4. 绘图
    output_img = script_dir / "data" / "pulse_analysis.png"
    plot_pulse_analysis(df, peaks, hr, save_path=str(output_img))


if __name__ == "__main__":
    main()
