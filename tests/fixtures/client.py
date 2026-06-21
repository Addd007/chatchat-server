"""
HTTP 客户端 Fixture

用途：为测试提供 HTTP 客户端
功能：
    - 异步客户端：用于测试异步端点
    - 同步客户端：用于测试同步端点
"""

import pytest
from httpx import AsyncClient, Client
from fastapi import FastAPI


@pytest.fixture
async def async_client(app: FastAPI) -> AsyncClient:
    """
    提供异步 HTTP 客户端
    
    用途：用于发送异步 HTTP 请求到应用
    作用域：function（每个测试函数独立）
    
    参数：
        app: FastAPI 应用实例 fixture
    
    Yields：
        AsyncClient 实例，用于发送异步 HTTP 请求
    
    特点：
        - 自动管理客户端生命周期
        - 使用 testserver 作为基础 URL
        - 测试结束后自动关闭连接
    """
    async with AsyncClient(app=app, base_url="http://testserver") as client:
        yield client


@pytest.fixture
def sync_client(app: FastAPI) -> Client:
    """
    提供同步 HTTP 客户端
    
    用途：用于发送同步 HTTP 请求到应用
    作用域：function（每个测试函数独立）
    
    参数：
        app: FastAPI 应用实例 fixture
    
    Yields：
        Client 实例，用于发送同步 HTTP 请求
    
    特点：
        - 自动管理客户端生命周期
        - 使用 testserver 作为基础 URL
        - 测试结束后自动关闭连接
    """
    with Client(app=app, base_url="http://testserver") as client:
        yield client
