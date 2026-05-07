"""PulseAI - 中医脉搏波分析系统 Flask 应用工厂"""

import os
from flask import Flask
from flask_cors import CORS
from flask_restful import Api
from loguru import logger


def create_app(config_name=None):
    """Flask 应用工厂"""
    app = Flask(__name__)

    # 加载配置
    config_name = config_name or os.getenv("FLASK_ENV", "development")
    app.config.from_object(f"config.{config_name.capitalize()}Config")

    # 初始化扩展
    CORS(app)
    api = Api(app)

    # 注册蓝图
    from app.api.v1.pulse import pulse_bp
    from app.api.v1.analysis import analysis_bp
    from app.api.v1.patient import patient_bp

    app.register_blueprint(pulse_bp, url_prefix="/api/v1/pulse")
    app.register_blueprint(analysis_bp, url_prefix="/api/v1/analysis")
    app.register_blueprint(patient_bp, url_prefix="/api/v1/patient")

    logger.info(f"PulseAI 启动完成 [环境: {config_name}]")
    return app
