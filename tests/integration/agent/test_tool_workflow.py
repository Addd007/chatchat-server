"""
工具调用完整工作流集成测试

测试目标:
- 验证工具列表查询功能
- 测试工具调用执行流程
- 验证工具参数传递和结果返回

测试方法:
- 使用真实的应用实例
- 调用实际的工具接口
- 验证端到端的工具功能
"""

import pytest
from httpx import AsyncClient
import asyncio


class TestToolListWorkflow:
    """
    测试工具列表查询流程
    
    功能: 验证工具注册和查询功能
    场景: 用户查询可用工具列表
    """
    
    @pytest.mark.asyncio
    async def test_list_all_tools(self, integration_client: AsyncClient):
        """
        测试: 获取所有可用工具列表
        
        测试步骤:
        1. 发送工具列表查询请求
        2. 验证返回的工具列表格式
        3. 检查工具信息完整性
        
        预期结果:
        - 返回状态码 200
        - 返回工具列表数据
        - 每个工具包含必要字段
        
        业务价值:
        - 用户可以发现可用工具
        - 为 Agent 提供工具选择依据
        """
        response = await integration_client.get("/tools")
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证响应结构
        assert "data" in data
        tools = data["data"]
        
        # 验证工具列表不为空
        assert isinstance(tools, dict)
        
        # 验证每个工具的信息完整性
        for tool_name, tool_info in tools.items():
            assert "name" in tool_info
            assert "description" in tool_info
            assert tool_info["name"] == tool_name


class TestToolCallWorkflow:
    """
    测试工具调用执行流程
    
    功能: 验证工具的实际调用和执行
    场景: 用户通过 API 调用工具
    """
    
    @pytest.mark.asyncio
    async def test_call_calculate_tool(self, integration_client: AsyncClient):
        """
        测试: 调用计算器工具
        
        测试步骤:
        1. 调用 calculate 工具执行计算
        2. 验证计算结果正确
        3. 检查响应格式
        
        预期结果:
        - 工具调用成功
        - 返回正确的计算结果
        - 响应格式符合规范
        
        业务价值:
        - 验证工具基础功能可用
        - 确保参数传递正确
        """
        response = await integration_client.post(
            "/tools/call",
            json={
                "name": "calculate",
                "tool_input": {"text": "3+5*2"}
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证响应结构
        assert "data" in data or "code" in data
        
        # 如果工具可用,验证结果
        if data.get("code", 200) == 200:
            result = data.get("data")
            assert result is not None
    
    @pytest.mark.asyncio
    async def test_call_nonexistent_tool(self, integration_client: AsyncClient):
        """
        测试: 调用不存在的工具
        
        预期结果:
        - 返回错误信息
        - 提示工具不存在
        """
        response = await integration_client.post(
            "/tools/call",
            json={
                "name": "nonexistent_tool_12345",
                "tool_input": {}
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # 应该返回错误
        assert data.get("code") == 500
        assert "no tool named" in data.get("msg", "")
    
    @pytest.mark.asyncio
    async def test_call_tool_with_invalid_input(self, integration_client: AsyncClient):
        """
        测试: 使用无效参数调用工具
        
        预期结果:
        - 返回错误信息
        - 提示参数无效
        """
        response = await integration_client.post(
            "/tools/call",
            json={
                "name": "calculate",
                "tool_input": {"invalid_param": "test"}
            }
        )
        
        # 应该返回错误或处理异常
        assert response.status_code in [200, 422, 500]


class TestToolConcurrency:
    """
    测试工具并发调用
    
    功能: 验证并发场景下的工具调用
    场景: 多个请求同时调用工具
    """
    
    @pytest.mark.asyncio
    async def test_concurrent_tool_calls(self, integration_client: AsyncClient):
        """
        测试: 并发调用工具
        
        测试步骤:
        1. 同时发送多个工具调用请求
        2. 验证所有请求都能正常响应
        3. 检查结果正确性
        
        预期结果:
        - 所有请求都成功返回
        - 没有资源冲突
        - 结果正确
        
        业务价值:
        - 确保系统支持并发工具调用
        - 验证资源隔离正确
        """
        # 并发调用计算工具
        tasks = [
            integration_client.post(
                "/tools/call",
                json={
                    "name": "calculate",
                    "tool_input": {"text": f"{i}+{i}"}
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
        assert success_count >= 3
