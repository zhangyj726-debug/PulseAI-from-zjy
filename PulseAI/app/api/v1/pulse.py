"""脉搏波数据接口"""

from flask import Blueprint, request, jsonify

pulse_bp = Blueprint("pulse", __name__)


@pulse_bp.route("/upload", methods=["POST"])
def upload_pulse():
    """上传脉搏波数据"""
    data = request.get_json()
    if not data or "signal" not in data:
        return jsonify({"error": "缺少信号数据"}), 400

    return jsonify({"message": "数据上传成功", "data_id": "tmp_id"}), 201


@pulse_bp.route("/<record_id>", methods=["GET"])
def get_pulse(record_id):
    """获取指定脉搏波记录"""
    return jsonify({"record_id": record_id, "status": "ok"}), 200
