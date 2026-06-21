"""
应用实例 Fixture

用途：为测试提供 FastAPI 应用实例
作用域：session（整个测试会话共享）
"""

import pytest
from fastapi import FastAPI


@pytest.fixture(scope="session")
def app() -> FastAPI:
    """
    创建测试用的 FastAPI 应用实例
    
    用途：提供应用实例供测试使用
    作用域：session（所有测试共享同一个应用实例）
    
    返回：
        FastAPI 应用实例
    
    特点：
        - 使用真实的应用配置
        - 包含所有路由和中间件
        - 整个测试会话只创建一次
    """
    from chatchat.server.api_server.server_app import create_app
    from chatchat.server.knowledge_base.migrate import create_tables

    create_tables()
    return create_app()
