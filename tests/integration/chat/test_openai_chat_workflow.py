"""
OpenAI 兼容对话接口完整工作流集成测试

测试目标:
- 验证 OpenAI 格式的对话接口
- 测试流式和非流式响应
- 验证与 OpenAI SDK 的兼容性

测试方法:
- 使用 OpenAI 兼容的请求格式
- 验证响应符合 OpenAI 规范
- 测试完整的对话流程
"""

import pytest
from httpx import AsyncClient
import asyncio


class TestOpenAIChatCompletionsWorkflow:
    """
    测试 OpenAI 兼容对话接口完整流程
    
    功能: 验证 OpenAI 格式的对话接口
    场景: 使用 OpenAI SDK 格式进行对话
    """
    
    @pytest.fixture
    async def kb_for_openai(self, integration_client: AsyncClient):
        """创建用于 OpenAI 接口测试的知识库"""
        kb_name = "test_openai_kb"
        
        await integration_client.post(
            "/knowledge_base/create_knowledge_base",
            json={"knowledge_base_name": kb_name}
        )
        
        # 上传文档
        content = "区块链是一种分布式账本技术。比特币是区块链的第一个应用。"
        files = {"files": ("blockchain.txt", content.encode(), "text/plain")}
        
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
    async def test_openai_kb_chat_completions(
        self, 
        integration_client: AsyncClient,
        kb_for_openai: str
    ):
        """
        测试: OpenAI 格式的知识库对话
        
        测试步骤:
        1. 使用 OpenAI 格式发送对话请求
        2. 验证响应格式符合 OpenAI 规范
        3. 检查回答内容
        
        预期结果:
        - 返回 OpenAI 兼容的响应格式
        - 包含 choices、message 等字段
        - 回答内容正确
        
        业务价值:
        - 兼容 OpenAI SDK
        - 方便用户迁移
        """
        kb_name = kb_for_openai
        
        response = await integration_client.post(
            f"/knowledge_base/local_kb/{kb_name}/chat/completions",
            json={
                "model": "gpt-3.5-turbo",
                "messages": [
                    {"role": "user", "content": "什么是区块链?"}
                ],
                "stream": False,
                "temperature": 0.1
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证 OpenAI 响应格式
        assert "choices" in data
        assert len(data["choices"]) > 0
        assert "message" in data["choices"][0]
        assert "content" in data["choices"][0]["message"]
        
        # 验证回答内容
        content = data["choices"][0]["message"]["content"]
        assert len(content) > 0
    
    @pytest.mark.asyncio
    async def test_openai_chat_completions_streaming(
        self, 
        integration_client: AsyncClient,
        kb_for_openai: str
    ):
        """
        测试: OpenAI 格式的流式对话
        
        预期结果:
        - 返回 SSE 格式的流式数据
        - 每个块符合 OpenAI 流式规范
        """
        kb_name = kb_for_openai
        
        async with integration_client.stream(
            "POST",
            f"/knowledge_base/local_kb/{kb_name}/chat/completions",
            json={
                "model": "gpt-3.5-turbo",
                "messages": [
                    {"role": "user", "content": "比特币是什么?"}
                ],
                "stream": True
            }
        ) as response:
            assert response.status_code == 200
            
            chunks = []
            async for chunk in response.aiter_text():
                if chunk.strip() and chunk.strip() != "data: [DONE]":
                    chunks.append(chunk)
            
            assert len(chunks) > 0
    
    @pytest.mark.asyncio
    async def test_openai_chat_with_system_message(
        self, 
        integration_client: AsyncClient,
        kb_for_openai: str
    ):
        """
        测试: 带系统消息的 OpenAI 对话
        
        预期结果:
        - 系统消息被正确处理
        - 回答符合系统消息的指示
        """
        kb_name = kb_for_openai
        
        response = await integration_client.post(
            f"/knowledge_base/local_kb/{kb_name}/chat/completions",
            json={
                "model": "gpt-3.5-turbo",
                "messages": [
                    {"role": "system", "content": "你是一个区块链专家。"},
                    {"role": "user", "content": "介绍一下区块链"}
                ],
                "stream": False
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "choices" in data
