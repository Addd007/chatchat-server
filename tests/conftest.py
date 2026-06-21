"""
全局测试配置和 Fixture

用途：为整个测试套件提供共享的配置和 Fixture
功能：
    - 配置 Python 路径
    - 注册共享 Fixture 模块
    - 提供全局 Mock 对象
    - 设置测试环境变量

特点：
    - pytest 自动发现并加载此文件
    - 所有测试文件都可以使用这里定义的 Fixture
    - 无需在测试文件中手动导入
"""

import os
import sys
import tempfile
from pathlib import Path

import pytest

# 将项目根目录添加到 Python 路径
# 作用：确保测试可以导入项目代码（如 chatchat.server）
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

_test_root = Path(tempfile.mkdtemp(prefix="chatchat-tests-"))
os.environ.setdefault("TESTING", "1")
os.environ.setdefault("CHATCHAT_ROOT", str(_test_root))
(_test_root / "data" / "knowledge_base").mkdir(parents=True, exist_ok=True)

# 注册共享的 Fixture 模块
# 作用：让所有测试文件都能使用这些模块中定义的 Fixture
# 包含：
#   - tests.fixtures.app: FastAPI 应用实例
#   - tests.fixtures.client: HTTP 客户端（同步/异步）
#   - tests.fixtures.database: 数据库引擎和会话
pytest_plugins = [
    "tests.fixtures.app",
    "tests.fixtures.client",
    "tests.fixtures.database",
]


@pytest.fixture(scope="session", autouse=True)
def setup_test_environment():
    """
    设置测试环境
    
    用途：在所有测试运行前后自动执行环境配置
    作用域：session（整个测试会话只执行一次）
    自动使用：autouse=True（无需在测试中显式声明）
    
    功能：
        - 设置 TESTING=1 环境变量
        - 测试结束后清理环境变量
    
    使用场景：
        - 让应用代码识别当前处于测试模式
        - 可用于切换配置（如使用测试数据库）
    """
    import os
    os.environ["TESTING"] = "1"
    os.environ["CHATCHAT_ROOT"] = str(_test_root)

    from chatchat.server.db.base import Base, engine
    from chatchat.server.db.models.conversation_model import ConversationModel
    from chatchat.server.db.models.knowledge_base_model import KnowledgeBaseModel
    from chatchat.server.db.models.knowledge_file_model import FileDocModel, KnowledgeFileModel
    from chatchat.server.db.models.knowledge_metadata_model import SummaryChunkModel
    from chatchat.server.db.models.mcp_connection_model import MCPConnectionModel
    from chatchat.server.db.models.message_model import MessageModel

    _ = (
        ConversationModel,
        KnowledgeBaseModel,
        FileDocModel,
        KnowledgeFileModel,
        SummaryChunkModel,
        MCPConnectionModel,
        MessageModel,
    )
    Base.metadata.create_all(bind=engine)
    yield
    os.environ.pop("TESTING", None)


@pytest.fixture
def mock_llm():
    """
    提供 Mock 大语言模型
    
    用途：在测试中替代真实的 LLM 调用
    作用域：function（每个测试函数独立）
    
    返回：
        MockLLM 实例，返回预设的响应文本
    
    使用示例：
        def test_chat(mock_llm):
            response = mock_llm("你好")
            assert response == "Mock response"
    
    优势：
        - 测试快速（无需网络请求）
        - 结果可预测
        - 不消耗 API 配额
    """
    from tests.mocks import MockLLM
    return MockLLM()


@pytest.fixture
def mock_embeddings():
    """
    提供 Mock 嵌入模型
    
    用途：在测试中替代真实的文本嵌入向量生成
    作用域：function（每个测试函数独立）
    
    返回：
        MockEmbeddings 实例，返回固定的向量 [0.1, 0.1, ...]
    
    使用示例：
        def test_search(mock_embeddings):
            vector = mock_embeddings.embed_query("测试文本")
            assert len(vector) == 768
    
    优势：
        - 避免调用真实的嵌入模型
        - 测试执行速度快
        - 结果一致可重复
    """
    from tests.mocks import MockEmbeddings
    return MockEmbeddings()


@pytest.fixture
def mock_kb_service():
    """
    提供 Mock 知识库服务
    
    用途：在测试中模拟知识库的 CRUD 操作
    作用域：function（每个测试函数独立）
    
    返回：
        MockKBService 实例，模拟知识库创建、删除等操作
    
    使用示例：
        def test_create_kb(mock_kb_service):
            result = mock_kb_service.create_kb()
            assert result is True
            assert mock_kb_service.created is True
    
    优势：
        - 不操作真实数据库
        - 可以模拟成功和失败场景
        - 跟踪操作状态
    """
    from tests.mocks import MockKBService
    return MockKBService()


@pytest.fixture
def mock_vector_store():
    """
    提供 Mock 向量存储
    
    用途：在测试中模拟向量数据库的搜索和存储
    作用域：function（每个测试函数独立）
    
    返回：
        MockVectorStore 实例，模拟相似度搜索
    
    使用示例：
        def test_search(mock_vector_store):
            results = mock_vector_store.similarity_search_with_score_by_vector(
                embedding=[0.1] * 768,
                k=5
            )
            assert len(results) <= 5
    
    优势：
        - 不依赖真实的向量数据库
        - 可以预设搜索结果
        - 测试快速稳定
    """
    from tests.mocks import MockVectorStore
    return MockVectorStore()
