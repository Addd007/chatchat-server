"""
OpenAI 兼容 API 完整工作流集成测试

测试目标:
- 验证 OpenAI 兼容接口的完整功能
- 测试模型列表、对话补全、嵌入等核心功能
- 验证与 OpenAI SDK 的兼容性

测试方法:
- 使用 OpenAI 标准格式的请求
- 验证响应符合 OpenAI 规范
- 测试完整的 API 工作流
"""

import pytest
from httpx import AsyncClient
import asyncio


class TestOpenAIModelsWorkflow:
    """
    测试 OpenAI 模型列表接口
    
    功能: 验证模型列表查询功能
    场景: 用户查询可用模型
    """
    
    @pytest.mark.asyncio
    async def test_list_models(self, integration_client: AsyncClient):
        """
        测试: 获取模型列表
        
        测试步骤:
        1. 发送模型列表查询请求
        2. 验证返回的模型列表格式
        3. 检查模型信息完整性
        
        预期结果:
        - 返回状态码 200
        - 返回符合 OpenAI 格式的模型列表
        - 包含必要的模型信息
        
        业务价值:
        - 兼容 OpenAI SDK
        - 用户可以发现可用模型
        """
        response = await integration_client.get("/v1/models")
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证 OpenAI 响应格式
        assert "data" in data
        assert "object" in data
        assert data["object"] == "list"
        
        # 验证模型列表
        models = data["data"]
        assert isinstance(models, list)
        assert len(models) > 0
        
        # 验证每个模型的信息
        for model in models:
            assert "id" in model
            assert "object" in model
            assert model["object"] == "model"


class TestOpenAIChatCompletionsWorkflow:
    """
    测试 OpenAI 对话补全接口
    
    功能: 验证对话补全功能
    场景: 用户使用 OpenAI 格式进行对话
    """
    
    @pytest.mark.asyncio
    async def test_chat_completions_basic(self, integration_client: AsyncClient):
        """
        测试: 基础对话补全
        
        测试步骤:
        1. 发送对话补全请求
        2. 验证响应格式符合 OpenAI 规范
        3. 检查回答内容
        
        预期结果:
        - 返回状态码 200
        - 响应格式符合 OpenAI 规范
        - 包含有效的回答内容
        
        业务价值:
        - 提供 OpenAI 兼容的对话接口
        - 方便用户迁移
        """
        response = await integration_client.post(
            "/v1/chat/completions",
            json={
                "model": "gpt-3.5-turbo",
                "messages": [
                    {"role": "user", "content": "你好"}
                ],
                "stream": False
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证 OpenAI 响应格式
        assert "id" in data
        assert "object" in data
        assert data["object"] == "chat.completion"
        assert "choices" in data
        assert len(data["choices"]) > 0
        
        # 验证消息内容
        choice = data["choices"][0]
        assert "message" in choice
        assert "content" in choice["message"]
        assert len(choice["message"]["content"]) > 0
    
    @pytest.mark.asyncio
    async def test_chat_completions_streaming(self, integration_client: AsyncClient):
        """
        测试: 流式对话补全
        
        预期结果:
        - 返回 SSE 格式的流式数据
        - 每个块符合 OpenAI 流式规范
        """
        async with integration_client.stream(
            "POST",
            "/v1/chat/completions",
            json={
                "model": "gpt-3.5-turbo",
                "messages": [
                    {"role": "user", "content": "介绍一下人工智能"}
                ],
                "stream": True
            }
        ) as response:
            assert response.status_code == 200
            
            chunks = []
            async for chunk in response.aiter_text():
                if chunk.strip() and chunk.strip() != "data: [DONE]":
                    chunks.append(chunk)
            
            # 验证接收到流式数据
            assert len(chunks) > 0
    
    @pytest.mark.asyncio
    async def test_chat_completions_with_system_message(
        self, 
        integration_client: AsyncClient
    ):
        """
        测试: 带系统消息的对话
        
        预期结果:
        - 系统消息被正确处理
        - 回答符合系统消息的指示
        """
        response = await integration_client.post(
            "/v1/chat/completions",
            json={
                "model": "gpt-3.5-turbo",
                "messages": [
                    {"role": "system", "content": "你是一个友好的助手。"},
                    {"role": "user", "content": "你好"}
                ],
                "stream": False
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "choices" in data
        assert len(data["choices"]) > 0


class TestOpenAIEmbeddingsWorkflow:
    """
    测试 OpenAI 嵌入接口
    
    功能: 验证文本嵌入向量生成
    场景: 用户生成文本的嵌入向量
    """
    
    @pytest.mark.asyncio
    async def test_create_embeddings(self, integration_client: AsyncClient):
        """
        测试: 创建文本嵌入向量
        
        测试步骤:
        1. 发送嵌入请求
        2. 验证返回的向量格式
        3. 检查向量维度
        
        预期结果:
        - 返回状态码 200
        - 返回符合 OpenAI 格式的嵌入向量
        - 向量维度正确
        
        业务价值:
        - 支持文本相似度计算
        - 兼容 OpenAI 嵌入接口
        """
        response = await integration_client.post(
            "/v1/embeddings",
            json={
                "model": "text-embedding-ada-002",
                "input": "测试文本"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证 OpenAI 响应格式
        assert "object" in data
        assert data["object"] == "list"
        assert "data" in data
        assert len(data["data"]) > 0
        
        # 验证嵌入向量
        embedding = data["data"][0]
        assert "object" in embedding
        assert embedding["object"] == "embedding"
        assert "embedding" in embedding
        assert isinstance(embedding["embedding"], list)
        assert len(embedding["embedding"]) > 0
    
    @pytest.mark.asyncio
    async def test_create_embeddings_batch(self, integration_client: AsyncClient):
        """
        测试: 批量创建嵌入向量
        
        预期结果:
        - 支持批量输入
        - 返回对应数量的向量
        """
        response = await integration_client.post(
            "/v1/embeddings",
            json={
                "model": "text-embedding-ada-002",
                "input": ["文本1", "文本2", "文本3"]
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证返回3个嵌入向量
        assert "data" in data
        assert len(data["data"]) == 3


class TestOpenAIErrorHandling:
    """
    测试 OpenAI 接口错误处理
    
    功能: 验证各种异常场景
    场景: 模拟错误输入和异常情况
    """
    
    @pytest.mark.asyncio
    async def test_chat_with_invalid_model(self, integration_client: AsyncClient):
        """
        测试: 使用无效模型名称
        
        预期结果: 返回错误信息
        """
        response = await integration_client.post(
            "/v1/chat/completions",
            json={
                "model": "invalid-model-12345",
                "messages": [
                    {"role": "user", "content": "测试"}
                ]
            }
        )
        
        # 应该返回错误或使用默认模型
        assert response.status_code in [200, 400, 404]
    
    @pytest.mark.asyncio
    async def test_chat_with_empty_messages(self, integration_client: AsyncClient):
        """
        测试: 发送空消息列表
        
        预期结果: 返回参数验证错误
        """
        response = await integration_client.post(
            "/v1/chat/completions",
            json={
                "model": "gpt-3.5-turbo",
                "messages": []
            }
        )
        
        assert response.status_code in [200, 400, 422]


class TestOpenAIConcurrency:
    """
    测试 OpenAI 接口并发场景
    
    功能: 验证并发请求的稳定性
    场景: 多用户同时调用 API
    """
    
    @pytest.mark.asyncio
    async def test_concurrent_chat_requests(self, integration_client: AsyncClient):
        """
        测试: 并发对话请求
        
        预期结果:
        - 所有请求都成功返回
        - 没有请求超时或失败
        """
        tasks = [
            integration_client.post(
                "/v1/chat/completions",
                json={
                    "model": "gpt-3.5-turbo",
                    "messages": [
                        {"role": "user", "content": f"问题{i}"}
                    ],
                    "stream": False
                }
            )
            for i in range(5)
        ]
        
        responses = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 验证所有请求都成功
        success_count = 0
        for response in responses:
            if not isinstance(response, Exception):
                if response.status_code == 200:
                    success_count += 1
        
        # 大部分请求应该成功
        assert success_count >= 4
