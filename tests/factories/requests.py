"""
测试数据工厂 - 请求相关

用途：创建测试中使用的 API 请求数据
功能：提供对话请求和 OpenAI 兼容请求的构建方法
"""

from typing import Any, Dict, List, Optional


class ChatRequestFactory:
    """
    对话请求测试数据工厂
    
    用途：创建对话 API 请求的测试数据
    功能：生成符合对话 API 要求的请求结构
    """
    
    @staticmethod
    def build(
        query: str = "Test query",
        history: Optional[List[Dict]] = None,
        stream: bool = False,
        model: str = "gpt-3.5-turbo",
        temperature: float = 0.1,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        构建对话请求测试数据
        
        参数：
            query: 用户查询文本
            history: 对话历史记录
            stream: 是否使用流式输出
            model: 模型名称
            temperature: 温度参数（控制随机性）
            max_tokens: 最大生成 token 数
            **kwargs: 其他自定义字段
        
        返回：
            对话请求数据字典
        """
        return {
            "query": query,
            "history": history or [],
            "stream": stream,
            "model": model,
            "temperature": temperature,
            "max_tokens": max_tokens,
            **kwargs
        }


class OpenAIChatInputFactory:
    """
    OpenAI 兼容对话输入工厂
    
    用途：创建符合 OpenAI API 格式的对话请求
    功能：
        - 生成 OpenAI 格式的请求对象
        - 支持工具调用配置
        - 提供 model_dump 方法用于序列化
    """
    
    @staticmethod
    def build(
        messages: Optional[List[Dict]] = None,
        model: str = "gpt-3.5-turbo",
        stream: bool = False,
        temperature: float = 0.5,
        max_tokens: Optional[int] = None,
        tools: Optional[List] = None,
        tool_choice: Optional[Any] = None,
        **kwargs
    ):
        """
        构建 OpenAI 兼容的对话输入对象
        
        参数：
            messages: 对话消息列表，格式为 [{"role": "user", "content": "..."}]
            model: 模型名称
            stream: 是否使用流式输出
            temperature: 温度参数（0-2，控制随机性）
            max_tokens: 最大生成 token 数
            tools: 工具列表（用于 Function Calling）
            tool_choice: 工具选择策略
            **kwargs: 其他自定义字段
        
        返回：
            MockBody 对象，包含 model_dump 方法用于序列化
        """
        class MockBody:
            def __init__(self):
                self.messages = messages or [{"role": "user", "content": "test"}]
                self.model = model
                self.stream = stream
                self.temperature = temperature
                self.max_tokens = max_tokens
                self.tools = tools
                self.tool_choice = tool_choice
                self.model_extra = kwargs.get("model_extra", {})
            
            def model_dump(self, exclude_unset=False):
                """
                将对象转换为字典格式
                
                参数：
                    exclude_unset: 是否排除未设置的字段
                
                返回：
                    请求数据字典
                """
                result = {
                    "messages": self.messages,
                    "model": self.model,
                    "stream": self.stream,
                    "temperature": self.temperature,
                }
                if self.max_tokens is not None:
                    result["max_tokens"] = self.max_tokens
                if self.tools is not None:
                    result["tools"] = self.tools
                if self.tool_choice is not None:
                    result["tool_choice"] = self.tool_choice
                return result
        
        return MockBody()
