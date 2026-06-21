"""
测试 Fixture 模块

用途：提供测试中使用的所有 Fixture
包含：
    - app: FastAPI 应用实例
    - async_client: 异步 HTTP 客户端
    - sync_client: 同步 HTTP 客户端
    - db_session: 数据库会话（带自动回滚）

使用方式：
    在测试函数中声明需要的 fixture 作为参数即可自动注入
    
示例：
    def test_example(async_client, db_session):
        # async_client 和 db_session 会自动注入
        pass
"""

from tests.fixtures.app import *
from tests.fixtures.client import *
from tests.fixtures.database import *

__all__ = [
    "app",
    "async_client",
    "sync_client",
    "db_session",
]
