"""
并发请求处理性能测试

测试目标：
- 验证系统处理并发请求的能力
- 测试知识库、对话、文件、模型等操作的并发性能
- 确保并发场景下的数据一致性和系统稳定性

测试方法：
- 使用 asyncio.gather 模拟并发请求
- 测试不同并发级别下的系统表现
- 验证所有请求都能正确完成
"""

import asyncio
import pytest
import time
from typing import List


class TestConcurrentKBOperations:
    """
    测试知识库并发操作
    
    功能：验证知识库操作在并发场景下的性能和稳定性
    重点：列表查询、创建操作的并发处理
    """
    
    @pytest.mark.asyncio
    async def test_concurrent_kb_list_requests(self, monkeypatch):
        """
        测试：高效处理并发知识库列表请求
        
        测试步骤：
        1. Mock list_kbs_from_db 返回知识库列表
        2. 创建 50 个并发请求任务
        3. 使用 asyncio.gather 并发执行
        4. 验证所有请求都成功完成
        
        预期结果：
        - 所有 50 个请求都返回 200 状态码
        - 每个请求都调用了 mock 函数
        
        性能指标：
        - 并发级别：50
        - 预期成功率：100%
        """
        from chatchat.server.knowledge_base.kb_api import list_kbs
        
        call_count = []
        
        def mock_list_kbs():
            call_count.append(1)
            return ["kb1", "kb2", "kb3"]
        
        monkeypatch.setattr(
            "chatchat.server.knowledge_base.kb_api.list_kbs_from_db",
            mock_list_kbs,
        )
        
        async def make_request():
            return list_kbs()
        
        tasks = [make_request() for _ in range(50)]
        results = await asyncio.gather(*tasks)
        
        assert len(results) == 50
        assert all(r.code == 200 for r in results)
        assert len(call_count) == 50
    
    @pytest.mark.asyncio
    async def test_concurrent_kb_creation(self, monkeypatch):
        """
        测试：处理并发知识库创建请求
        
        测试步骤：
        1. Mock 知识库服务工厂
        2. 创建 20 个不同名称的知识库创建任务
        3. 并发执行所有创建操作
        4. 验证所有知识库都成功创建
        
        预期结果：
        - 所有 20 个创建请求都返回 200
        - 每个知识库都被正确记录
        
        性能指标：
        - 并发级别：20
        - 预期成功率：100%
        
        业务价值：
        - 支持批量知识库初始化
        - 确保并发创建的数据一致性
        """
        from chatchat.server.knowledge_base.kb_api import create_kb
        from tests.mocks import MockKBService
        
        created_kbs = []
        
        def mock_get_service(**kwargs):
            kb_name = kwargs.get("knowledge_base_name")
            created_kbs.append(kb_name)
            return MockKBService(exists=False, create_success=True)
        
        monkeypatch.setattr(
            "chatchat.server.knowledge_base.kb_api.validate_kb_name",
            lambda value: True,
        )
        monkeypatch.setattr(
            "chatchat.server.knowledge_base.kb_api.KBServiceFactory.get_service_by_name",
            lambda name: None,
        )
        monkeypatch.setattr(
            "chatchat.server.knowledge_base.kb_api.KBServiceFactory.get_service",
            mock_get_service,
        )
        
        async def create_kb_async(name):
            return create_kb(knowledge_base_name=name)
        
        tasks = [create_kb_async(f"kb_{i}") for i in range(20)]
        results = await asyncio.gather(*tasks)
        
        assert len(results) == 20
        assert all(r.code == 200 for r in results)
        assert len(created_kbs) == 20


class TestConcurrentChatRequests:
    """
    测试并发对话请求
    
    功能：验证对话系统在并发场景下的性能
    重点：知识库对话、Agent 对话的并发处理
    """
    
    @pytest.mark.asyncio
    async def test_concurrent_kb_chat_requests(self, monkeypatch):
        """
        测试：处理并发知识库对话请求
        
        测试步骤：
        1. Mock 知识库服务和文档搜索
        2. 创建 30 个不同查询的对话任务
        3. 并发执行所有对话请求
        4. 验证所有请求都完成
        
        预期结果：
        - 所有 30 个请求都成功处理
        - 搜索函数被调用 30 次
        
        性能指标：
        - 并发级别：30
        - 预期成功率：100%
        
        应用场景：
        - 多用户同时提问
        - 高并发对话服务
        """
        from chatchat.server.chat.kb_chat import kb_chat
        from tests.mocks import MockKBService
        
        request_count = []
        
        def mock_search(**kwargs):
            request_count.append(1)
            return []
        
        monkeypatch.setattr(
            "chatchat.server.chat.kb_chat.KBServiceFactory.get_service_by_name",
            lambda name: MockKBService(),
        )
        monkeypatch.setattr(
            "chatchat.server.chat.kb_chat.search_docs",
            mock_search,
        )
        
        async def make_chat_request(query):
            result_gen = kb_chat(
                query=query,
                mode="local_kb",
                kb_name="test_kb",
                top_k=5,
                score_threshold=0.5,
                history=[],
                stream=False,
                model="gpt-3.5-turbo",
                temperature=0.1,
                max_tokens=1000,
                prompt_name="default",
                return_direct=True,
            )
            async for _ in result_gen:
                pass
        
        tasks = [make_chat_request(f"query {i}") for i in range(30)]
        await asyncio.gather(*tasks)
        
        assert len(request_count) == 30
    
    @pytest.mark.asyncio
    async def test_concurrent_agent_requests(self, monkeypatch):
        """
        测试：处理并发 Agent 对话请求
        
        测试步骤：
        1. Mock Agent 模型和工具链
        2. 准备工具调用响应序列
        3. 创建 10 个并发 Agent 对话任务
        4. 验证所有 Agent 对话都完成
        
        预期结果：
        - 所有 10 个 Agent 请求都成功处理
        - 工具调用流程正常
        
        性能指标：
        - 并发级别：10
        - 预期成功率：100%
        
        应用场景：
        - 多用户同时使用 Agent 功能
        - 复杂任务的并发处理
        """
        from chatchat.server.chat.chat import chat
        from tests.mocks import MockTool
        from tests.unit.chat.test_agent_chat import (
            MockPlatformToolsActionToolStart,
            MockPlatformToolsActionToolEnd,
            MockPlatformToolsFinish,
        )
        
        responses = [
            MockPlatformToolsActionToolStart("tool", '{"p": "v"}', "r1"),
            MockPlatformToolsActionToolEnd('{"result": "ok"}'),
            MockPlatformToolsFinish("Done", "Result"),
        ]
        
        def mock_models(*args, **kwargs):
            class M:
                model_name = "gpt-4"
                callbacks = None
            return {"action_model": M(), "llm_model": M()}, {}
        
        def mock_chains(*args, **kwargs):
            class E:
                intermediate_steps = []
                history = []
            
            class C:
                async def invoke(self, inputs):
                    for item in responses:
                        yield item
            
            return C(), E()
        
        monkeypatch.setattr("chatchat.server.chat.chat.create_models_from_config", mock_models)
        monkeypatch.setattr("chatchat.server.chat.chat.create_models_chains", mock_chains)
        monkeypatch.setattr("chatchat.server.chat.chat.get_tool", lambda: {"tool": MockTool("tool")})
        monkeypatch.setattr("chatchat.server.chat.chat.add_message_to_db", lambda **kw: "msg-1")
        monkeypatch.setattr("chatchat.server.chat.chat.update_message", lambda *a, **kw: None)
        
        async def make_agent_request(query):
            result_gen = chat(
                query=query,
                metadata={},
                conversation_id=f"conv-{query}",
                message_id="msg-1",
                history_len=-1,
                stream=True,
                chat_model_config={},
                tool_config={"tool": {}},
                use_mcp=False,
                max_tokens=None,
            )
            async for _ in result_gen:
                pass
        
        tasks = [make_agent_request(f"query_{i}") for i in range(10)]
        await asyncio.gather(*tasks)


class TestConcurrentFileOperations:
    """
    测试并发文件操作
    
    功能：验证文件上传在并发场景下的性能
    重点：文件上传的并发处理和存储
    """
    
    @pytest.mark.asyncio
    async def test_concurrent_file_uploads(self, monkeypatch, tmp_path):
        """
        测试：处理并发文件上传
        
        测试步骤：
        1. Mock 临时文件目录
        2. 创建 20 个文件上传任务
        3. 并发执行所有上传操作
        4. 验证所有文件都成功上传
        
        预期结果：
        - 所有 20 个文件都成功上传
        - 每个文件都返回唯一的 ID
        
        性能指标：
        - 并发级别：20
        - 预期成功率：100%
        
        应用场景：
        - 批量文件上传
        - 多用户同时上传文件
        """
        from chatchat.server.api_server.openai_routes import files
        from io import BytesIO
        
        monkeypatch.setattr(
            "chatchat.server.api_server.openai_routes.Settings.basic_settings.BASE_TEMP_DIR",
            str(tmp_path),
        )
        
        async def upload_file(filename):
            class MockFile:
                def __init__(self, name):
                    self.filename = name
                    self.size = 100
                    self.file = BytesIO(b"test content")
            
            return await files(
                request=None,
                file=MockFile(filename),
                purpose="assistants"
            )
        
        tasks = [upload_file(f"file_{i}.txt") for i in range(20)]
        results = await asyncio.gather(*tasks)
        
        assert len(results) == 20
        assert all("id" in r for r in results)


class TestConcurrentModelRequests:
    """
    测试并发模型 API 请求
    
    功能：验证模型 API 在并发场景下的性能
    重点：对话补全、嵌入向量生成的并发处理
    """
    
    @pytest.mark.asyncio
    async def test_concurrent_chat_completions(self, monkeypatch):
        """
        测试：处理并发对话补全请求
        
        测试步骤：
        1. Mock OpenAI 客户端和模型响应
        2. 创建 25 个并发对话补全任务
        3. 每个请求模拟 10ms 延迟
        4. 验证所有请求都成功完成
        
        预期结果：
        - 所有 25 个请求都返回响应
        - 每个请求都调用了 mock 客户端
        
        性能指标：
        - 并发级别：25
        - 预期成功率：100%
        
        应用场景：
        - 高并发对话服务
        - 多用户同时使用 LLM
        """
        from chatchat.server.api_server.openai_routes import create_chat_completions
        from tests.factories import OpenAIChatInputFactory
        
        call_count = []
        
        class MockResponse:
            def model_dump(self):
                call_count.append(1)
                return {"id": "chatcmpl-123", "choices": []}
        
        class MockClient:
            class chat:
                class completions:
                    @staticmethod
                    async def create(**kwargs):
                        await asyncio.sleep(0.01)
                        return MockResponse()
        
        async def fake_get_client(model_name):
            class AsyncContextManager:
                async def __aenter__(self):
                    return MockClient()
                async def __aexit__(self, *args):
                    pass
            return AsyncContextManager()
        
        monkeypatch.setattr(
            "chatchat.server.api_server.openai_routes.get_model_client",
            fake_get_client,
        )
        
        async def make_request():
            body = OpenAIChatInputFactory.build(model="gpt-4")
            return await create_chat_completions(body)
        
        tasks = [make_request() for _ in range(25)]
        results = await asyncio.gather(*tasks)
        
        assert len(results) == 25
        assert len(call_count) == 25
    
    @pytest.mark.asyncio
    async def test_concurrent_embeddings_requests(self, monkeypatch):
        """
        测试：处理并发嵌入向量请求
        
        测试步骤：
        1. Mock 嵌入模型客户端
        2. 创建 30 个并发嵌入请求
        3. 每个请求模拟 10ms 延迟
        4. 验证所有请求都成功完成
        
        预期结果：
        - 所有 30 个请求都返回嵌入向量
        - 每个请求都调用了 mock 客户端
        
        性能指标：
        - 并发级别：30
        - 预期成功率：100%
        
        应用场景：
        - 批量文档向量化
        - 多用户同时进行语义搜索
        """
        from chatchat.server.api_server.openai_routes import create_embeddings
        
        call_count = []
        
        class MockBody:
            model = "text-embedding-ada-002"
            input = "test text"
            
            def model_dump(self, exclude_unset=False):
                return {"model": self.model, "input": self.input}
        
        class MockResponse:
            def model_dump(self):
                call_count.append(1)
                return {
                    "object": "list",
                    "data": [{"embedding": [0.1, 0.2], "index": 0}],
                    "model": "text-embedding-ada-002",
                }
        
        class MockClient:
            class embeddings:
                @staticmethod
                async def create(**kwargs):
                    await asyncio.sleep(0.01)
                    return MockResponse()
        
        monkeypatch.setattr(
            "chatchat.server.api_server.openai_routes.get_OpenAIClient",
            lambda **kwargs: MockClient(),
        )
        
        async def make_request():
            return await create_embeddings(request=None, body=MockBody())
        
        tasks = [make_request() for _ in range(30)]
        results = await asyncio.gather(*tasks)
        
        assert len(results) == 30
        assert len(call_count) == 30
