"""脉搏波分析接口"""

from flask import Blueprint, request, jsonify
import numpy as np
from core import SignalProcessor, FeatureExtractor

analysis_bp = Blueprint("analysis", __name__)


@analysis_bp.route("/process", methods=["POST"])
def process_signal():
    """信号预处理"""
    data = request.get_json()
    signal_data = data.get("signal", [])

    processor = SignalProcessor(sample_rate=data.get("sample_rate", 500))
    processed = processor.preprocess(np.array(signal_data, dtype=float))

    return jsonify({
        "processed_signal": processed.tolist()[:200],
        "length": len(processed),
    }), 200


@analysis_bp.route("/features", methods=["POST"])
def extract_features():
    """提取脉象特征"""
    data = request.get_json()
    signal_data = data.get("signal", [])

    extractor = FeatureExtractor()
    sig = np.array(signal_data, dtype=float)
    features = extractor.extract_pulse_features(
        sig, sample_rate=data.get("sample_rate", 500)
    )

    return jsonify({"features": features}), 200
