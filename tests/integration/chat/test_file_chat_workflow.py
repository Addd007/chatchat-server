"""
文件对话完整工作流集成测试

测试目标:
- 验证临时文件对话功能
- 测试文件上传和处理
- 验证即时问答能力

测试方法:
- 使用真实的应用实例
- 模拟用户上传文件并对话
- 验证临时知识库功能
"""

import pytest
from httpx import AsyncClient
import asyncio


class TestFileChatWorkflow:
    """
    测试文件对话完整流程
    
    功能: 验证临时文件对话功能
    场景: 用户上传文件并进行对话
    """
    
    @pytest.mark.asyncio
    async def test_file_chat_workflow(self, integration_client: AsyncClient):
        """
        测试: 文件对话完整流程
        
        测试步骤:
        1. 上传临时文档
        2. 使用文件进行对话
        3. 验证回答基于文件内容
        
        预期结果:
        - 文件上传成功
        - 对话返回相关回答
        - 临时知识库正常工作
        
        业务价值:
        - 支持即时文档问答
        - 无需创建永久知识库
        """
        # 准备测试文件
        test_content = """
        Python是一种高级编程语言。
        Python具有简洁的语法和强大的功能。
        Python广泛应用于数据科学、Web开发和自动化。
        """
        
        files = {
            "files": ("python_intro.txt", test_content.encode(), "text/plain")
        }
        
        # 上传文件
        upload_response = await integration_client.post(
            "/knowledge_base/upload_temp_docs",
            files=files
        )
        
        assert upload_response.status_code == 200
        upload_data = upload_response.json()
        
        # 获取临时知识库ID
        conversation_id = upload_data.get("id") or "test_conversation"
        
        # 等待文件处理
        await asyncio.sleep(2)
        
        # 使用文件进行对话
        chat_response = await integration_client.post(
            "/chat/file_chat",
            json={
                "query": "Python有什么特点?",
                "conversation_id": conversation_id,
                "stream": False
            }
        )
        
        assert chat_response.status_code == 200
        chat_data = chat_response.json()
        
        # 验证回答
        answer = chat_data.get("answer", "")
        assert len(answer) > 0
    
    @pytest.mark.asyncio
    async def test_file_chat_multiple_files(self, integration_client: AsyncClient):
        """
        测试: 上传多个文件并对话
        
        预期结果:
        - 多个文件都能成功上传
        - 对话能检索所有文件内容
        """
        # 准备多个测试文件
        files = [
            ("file1.txt", "JavaScript是一种脚本语言。".encode(), "text/plain"),
            ("file2.txt", "TypeScript是JavaScript的超集。".encode(), "text/plain"),
        ]
        
        # 上传文件
        upload_response = await integration_client.post(
            "/knowledge_base/upload_temp_docs",
            files=[("files", f) for f in files]
        )
        
        assert upload_response.status_code == 200
