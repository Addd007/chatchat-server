"""
测试数据工厂模块

用途：提供测试中使用的数据构建工具
包含：
    - KnowledgeBaseFactory: 知识库数据工厂
    - DocumentFactory: 文档数据工厂
    - ChatRequestFactory: 对话请求工厂
    - OpenAIChatInputFactory: OpenAI 兼容请求工厂
"""

from tests.factories.models import *
from tests.factories.requests import *

__all__ = [
    "KnowledgeBaseFactory",
    "DocumentFactory",
    "ChatRequestFactory",
    "OpenAIChatInputFactory",
]
