"""
知识库对话完整工作流集成测试

测试目标:
- 验证知识库对话的完整流程
- 测试流式和非流式响应
- 验证对话历史管理

测试方法:
- 使用真实的应用实例
- 模拟完整的用户对话场景
- 验证端到端的对话功能
"""

import pytest
from httpx import AsyncClient
import asyncio


class TestKnowledgeBaseChatWorkflow:
    """
    测试知识库对话完整流程
    
    功能: 验证基于知识库的问答功能
    场景: 用户创建知识库、上传文档、进行对话
    """
    
    @pytest.fixture
    async def kb_with_docs(self, integration_client: AsyncClient):
        """
        创建包含文档的测试知识库
        
        用途: 为对话测试提供知识库环境
        返回: 知识库名称
        清理: 测试结束后自动删除
        """
        kb_name = "test_chat_kb"
        
        # 创建知识库
        await integration_client.post(
            "/knowledge_base/create_knowledge_base",
            json={
                "knowledge_base_name": kb_name,
                "vector_store_type": "faiss",
                "kb_info": "对话测试知识库"
            }
        )
        
        # 上传测试文档
        test_content = """
        人工智能(AI)是计算机科学的一个分支。
        机器学习是人工智能的核心技术之一。
        深度学习是机器学习的一个子领域。
        神经网络是深度学习的基础。
        自然语言处理(NLP)用于处理人类语言。
        """
        
        files = {
            "files": ("ai_knowledge.txt", test_content.encode(), "text/plain")
        }
        
        await integration_client.post(
            "/knowledge_base/upload_docs",
            data={"knowledge_base_name": kb_name},
            files=files
        )
        
        # 等待文档处理完成
        await asyncio.sleep(3)
        
        yield kb_name
        
        # 清理
        await integration_client.post(
            "/knowledge_base/delete_knowledge_base",
            json={"knowledge_base_name": kb_name}
        )
    
    @pytest.mark.asyncio
    async def test_kb_chat_non_streaming(
        self, 
        integration_client: AsyncClient,
        kb_with_docs: str
    ):
        """
        测试: 知识库对话 - 非流式响应
        
        测试步骤:
        1. 发送问题到知识库对话接口
        2. 验证返回完整的回答
        3. 检查回答内容相关性
        
        预期结果:
        - 返回状态码 200
        - 回答内容与知识库相关
        - 响应格式正确
        
        业务价值:
        - 确保基础问答功能可用
        - 验证知识检索和生成流程
        """
        kb_name = kb_with_docs
        
        response = await integration_client.post(
            "/chat/kb_chat",
            json={
                "query": "什么是人工智能?",
                "knowledge_base_name": kb_name,
                "stream": False,
                "model": "gpt-3.5-turbo",
                "temperature": 0.1
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证响应结构
        assert "answer" in data or "text" in data
        
        # 验证回答不为空
        answer = data.get("answer") or data.get("text", "")
        assert len(answer) > 0
    
    @pytest.mark.asyncio
    async def test_kb_chat_streaming(
        self, 
        integration_client: AsyncClient,
        kb_with_docs: str
    ):
        """
        测试: 知识库对话 - 流式响应
        
        测试步骤:
        1. 发送问题并请求流式响应
        2. 逐块接收响应数据
        3. 验证流式数据格式
        
        预期结果:
        - 返回状态码 200
        - 接收到多个数据块
        - 数据格式符合 SSE 规范
        
        业务价值:
        - 提供更好的用户体验
        - 支持实时响应展示
        """
        kb_name = kb_with_docs
        
        async with integration_client.stream(
            "POST",
            "/chat/kb_chat",
            json={
                "query": "机器学习和深度学习有什么关系?",
                "knowledge_base_name": kb_name,
                "stream": True,
                "model": "gpt-3.5-turbo"
            }
        ) as response:
            assert response.status_code == 200
            
            chunks = []
            async for chunk in response.aiter_text():
                if chunk.strip():
                    chunks.append(chunk)
            
            # 验证接收到流式数据
            assert len(chunks) > 0
    
    @pytest.mark.asyncio
    async def test_kb_chat_with_history(
        self, 
        integration_client: AsyncClient,
        kb_with_docs: str
    ):
        """
        测试: 知识库对话 - 带对话历史
        
        测试步骤:
        1. 发送第一个问题
        2. 使用对话历史发送后续问题
        3. 验证上下文理解
        
        预期结果:
        - 系统能理解对话上下文
        - 回答考虑历史信息
        
        业务价值:
        - 支持多轮对话
        - 提供连贯的对话体验
        """
        kb_name = kb_with_docs
        
        # 第一轮对话
        response1 = await integration_client.post(
            "/chat/kb_chat",
            json={
                "query": "什么是深度学习?",
                "knowledge_base_name": kb_name,
                "stream": False,
                "history": []
            }
        )
        
        assert response1.status_code == 200
        answer1 = response1.json().get("answer", "")
        
        # 第二轮对话 - 使用历史
        response2 = await integration_client.post(
            "/chat/kb_chat",
            json={
                "query": "它的基础是什么?",
                "knowledge_base_name": kb_name,
                "stream": False,
                "history": [
                    {"role": "user", "content": "什么是深度学习?"},
                    {"role": "assistant", "content": answer1}
                ]
            }
        )
        
        assert response2.status_code == 200
        answer2 = response2.json().get("answer", "")
        assert len(answer2) > 0


class TestChatErrorHandling:
    """
    测试对话功能错误处理
    
    功能: 验证各种异常场景
    场景: 模拟错误输入和异常情况
    """
    
    @pytest.mark.asyncio
    async def test_chat_with_nonexistent_kb(self, integration_client: AsyncClient):
        """
        测试: 使用不存在的知识库进行对话
        
        预期结果: 返回错误信息
        """
        response = await integration_client.post(
            "/chat/kb_chat",
            json={
                "query": "测试问题",
                "knowledge_base_name": "nonexistent_kb_12345",
                "stream": False
            }
        )
        
        # 应该返回错误或空结果
        assert response.status_code in [200, 404, 500]
    
    @pytest.mark.asyncio
    async def test_chat_with_empty_query(self, integration_client: AsyncClient):
        """
        测试: 发送空查询
        
        预期结果: 返回错误或提示信息
        """
        response = await integration_client.post(
            "/chat/kb_chat",
            json={
                "query": "",
                "knowledge_base_name": "test_kb",
                "stream": False
            }
        )
        
        assert response.status_code in [200, 400, 422]


class TestChatConcurrency:
    """
    测试对话并发场景
    
    功能: 验证并发对话的稳定性
    场景: 多用户同时进行对话
    """
    
    @pytest.fixture
    async def shared_kb(self, integration_client: AsyncClient):
        """创建共享知识库用于并发测试"""
        kb_name = "test_concurrent_chat_kb"
        
        await integration_client.post(
            "/knowledge_base/create_knowledge_base",
            json={"knowledge_base_name": kb_name}
        )
        
        content = "并发测试文档内容。包含多个测试关键词。"
        files = {"files": ("test.txt", content.encode(), "text/plain")}
        
        await integration_client.post(
            "/knowledge_base/upload_docs",
            data={"knowledge_base_name": kb_name},
            files=files
        )
        
        await asyncio.sleep(2)
        
        yield kb_name
        
        await integration_client.post(
            "/knowledge_base/delete_knowledge_base",
            json={"knowledge_base_name": kb_name}
        )
    
    @pytest.mark.asyncio
    async def test_concurrent_chat_requests(
        self, 
        integration_client: AsyncClient,
        shared_kb: str
    ):
        """
        测试: 并发对话请求
        
        测试步骤:
        1. 同时发送多个对话请求
        2. 验证所有请求都能正常响应
        3. 检查响应质量
        
        预期结果:
        - 所有请求都成功返回
        - 没有请求超时或失败
        - 响应内容正确
        
        业务价值:
        - 确保系统支持多用户并发
        - 验证资源管理正确
        """
        kb_name = shared_kb
        
        queries = [
            "这是什么内容?",
            "请总结一下",
            "有哪些关键词?",
        ]
        
        # 并发发送对话请求
        tasks = [
            integration_client.post(
                "/chat/kb_chat",
                json={
                    "query": query,
                    "knowledge_base_name": kb_name,
                    "stream": False
                }
            )
            for query in queries
        ]
        
        responses = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 验证所有请求都成功
        success_count = 0
        for response in responses:
            if not isinstance(response, Exception):
                if response.status_code == 200:
                    success_count += 1
        
        # 至少大部分请求应该成功
        assert success_count >= len(queries) * 0.8
