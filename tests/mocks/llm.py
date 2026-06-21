"""
Mock 大语言模型和回调处理器

用途：在测试中模拟 LLM 的响应和流式输出
功能：提供同步、异步和流式响应模拟
"""

from typing import Any, AsyncIterator, Dict, List, Optional


class MockLLM:
    """
    Mock 大语言模型
    
    用途：模拟 LLM 的文本生成功能
    功能：
        - 返回预设的响应文本
        - 支持同步和异步调用
        - 可自定义响应内容
    
    参数：
        response: 预设的响应文本，默认 "Mock response"
        **kwargs: 其他参数
    """
    
    def __init__(self, response: str = "Mock response", **kwargs):
        self.response = response
        self.kwargs = kwargs
    
    async def agenerate(self, prompts: List[str], **kwargs) -> Any:
        """
        异步生成文本响应
        
        参数：
            prompts: 提示词列表
            **kwargs: 生成参数
        
        返回：
            包含生成文本的 MockResult 对象
        """
        class MockGeneration:
            def __init__(self, text):
                self.text = text
        
        class MockResult:
            def __init__(self, text):
                self.generations = [[MockGeneration(text)]]
        
        return MockResult(self.response)
    
    def __call__(self, prompt: str, **kwargs) -> str:
        """
        同步调用生成文本
        
        参数：
            prompt: 提示词
            **kwargs: 生成参数
        
        返回：
            预设的响应文本
        """
        return self.response


class MockCallbackHandler:
    """
    Mock 回调处理器
    
    用途：模拟流式响应的回调处理
    功能：
        - 提供异步迭代器接口
        - 模拟流式输出
        - 跟踪完成状态
    
    参数：
        responses: 流式响应的文本片段列表
    """
    
    def __init__(self, responses: Optional[List[str]] = None):
        self.responses = responses or ["Mock", " streaming", " response"]
        self._done = False
    
    async def aiter(self) -> AsyncIterator[str]:
        """
        异步迭代器，逐个返回响应片段
        
        用途：模拟流式输出
        
        Yields：
            响应文本片段
        """
        for response in self.responses:
            yield response
        self._done = True
    
    @property
    def done(self) -> bool:
        """
        检查流式输出是否完成
        
        返回：
            True 表示已完成，False 表示未完成
        """
        return self._done
