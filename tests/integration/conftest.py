"""
集成测试配置

用途：为集成测试提供 Fixture 和配置
功能：
    - 创建带有真实依赖的应用实例
    - 提供异步 HTTP 客户端
"""

import pytest


@pytest.fixture(scope="session")
def integration_app():
    """
    创建集成测试用的应用实例
    
    用途：提供带有真实依赖的应用，用于集成测试
    作用域：session（整个测试会话共享）
    
    返回：
        FastAPI 应用实例
    """
    from chatchat.server.api_server.server_app import create_app
    return create_app()


@pytest.fixture
async def integration_client(integration_app):
    """
    提供集成测试用的异步 HTTP 客户端
    
    用途：用于发送 HTTP 请求到应用
    作用域：function（每个测试函数独立）
    
    参数：
        integration_app: 应用实例 fixture
    
    Yields：
        AsyncClient 实例，用于发送异步 HTTP 请求
    """
    from httpx import AsyncClient
    
    async with AsyncClient(app=integration_app, base_url="http://testserver") as client:
        yield client
