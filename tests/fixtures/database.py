"""
数据库 Fixture

用途：为测试提供数据库引擎和会话
功能：
    - 创建内存数据库引擎
    - 提供自动回滚的数据库会话
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker


@pytest.fixture(scope="session")
def db_engine():
    """
    创建测试用的内存数据库引擎
    
    用途：提供 SQLite 内存数据库引擎供测试使用
    作用域：session（整个测试会话共享）
    
    Yields：
        SQLAlchemy Engine 实例
    
    特点：
        - 使用内存数据库（速度快，不产生文件）
        - 测试结束后自动清理
        - 不输出 SQL 日志（echo=False）
    
    清理：
        测试会话结束后调用 engine.dispose() 释放资源
    """
    engine = create_engine("sqlite:///:memory:", echo=False)
    yield engine
    engine.dispose()


@pytest.fixture
def db_session(db_engine) -> Session:
    """
    提供带自动回滚的数据库会话
    
    用途：为每个测试提供独立的数据库会话
    作用域：function（每个测试函数独立）
    
    参数：
        db_engine: 数据库引擎 fixture
    
    Yields：
        SQLAlchemy Session 实例
    
    特点：
        - 每个测试使用独立的会话
        - 测试结束后自动回滚所有更改
        - 确保测试之间的数据隔离
    
    清理：
        1. 回滚所有未提交的更改
        2. 关闭会话连接
    """
    SessionLocal = sessionmaker(bind=db_engine)
    session = SessionLocal()
    
    try:
        yield session
    finally:
        session.rollback()
        session.close()
