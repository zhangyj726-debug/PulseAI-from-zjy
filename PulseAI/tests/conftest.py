"""测试配置"""

import pytest
from app import create_app


@pytest.fixture
def app():
    """创建测试用 Flask 应用"""
    app = create_app("testing")
    yield app


@pytest.fixture
def client(app):
    """创建测试客户端"""
    return app.test_client()
