"""患者管理接口"""

from flask import Blueprint, request, jsonify

patient_bp = Blueprint("patient", __name__)


@patient_bp.route("/", methods=["GET"])
def list_patients():
    """获取患者列表"""
    return jsonify({"patients": []}), 200


@patient_bp.route("/", methods=["POST"])
def create_patient():
    """创建患者记录"""
    data = request.get_json()
    if not data or "name" not in data:
        return jsonify({"error": "缺少患者姓名"}), 400

    return jsonify({"message": "患者创建成功"}), 201


@patient_bp.route("/<patient_id>", methods=["GET"])
def get_patient(patient_id):
    """获取患者详情"""
    return jsonify({"patient_id": patient_id}), 200
