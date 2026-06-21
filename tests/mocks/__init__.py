"""
Mock 对象模块

用途：提供测试中使用的所有 Mock 对象
包含：
    - MockEmbeddings: Mock 嵌入模型
    - MockLLM: Mock 大语言模型
    - MockCallbackHandler: Mock 回调处理器
    - MockKBService: Mock 知识库服务
    - MockVectorStore: Mock 向量存储
    - MockTool: Mock Agent 工具
"""

from tests.mocks.embeddings import *
from tests.mocks.llm import *
from tests.mocks.services import *

__all__ = [
    "MockEmbeddings",
    "MockLLM",
    "MockCallbackHandler",
    "MockKBService",
    "MockVectorStore",
    "MockTool",
]
