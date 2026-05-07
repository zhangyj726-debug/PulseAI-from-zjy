"""通用工具函数"""

import json
import numpy as np


class NumpyEncoder(json.JSONEncoder):
    """NumPy 类型 JSON 序列化器"""

    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        if isinstance(obj, np.floating):
            return float(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        return super().default(obj)


def validate_signal(signal_data: list, min_length: int = 250) -> bool:
    """校验脉搏波信号数据"""
    if not signal_data or len(signal_data) < min_length:
        return False
    return all(isinstance(x, (int, float)) for x in signal_data)
