"""
API 基础集成测试

测试目标：
- 验证 API 的基本功能
- 测试路由和重定向
- 确保端点可访问性

测试方法：
- 使用真实的应用实例
- 发送实际的 HTTP 请求
- 验证响应状态和行为
"""

import pytest


class TestRootEndpoint:
    """
    测试根端点行为
    
    功能：验证根路径的重定向逻辑
    """
    
    @pytest.mark.asyncio
    async def test_redirects_to_docs(self, async_client):
        """
        测试：根路径重定向到 API 文档
        
        测试步骤：
        1. 发送 GET 请求到根路径 "/"
        2. 设置 follow_redirects=False 不自动跟随重定向
        3. 验证响应状态码和重定向位置
        
        预期结果：
        - 状态码为 307（临时重定向）
        - Location 头指向 "/docs"
        
        业务价值：
        - 提供友好的 API 文档访问
        - 改善开发者体验
        """
        response = await async_client.get("/", follow_redirects=False)
        
        assert response.status_code == 307
        assert response.headers["location"] == "/docs"
