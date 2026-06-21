"""
Mock 嵌入模型

用途：在测试中模拟文本嵌入向量生成
功能：提供同步和异步的嵌入向量生成方法
"""

from typing import List


class MockEmbeddings:
    """
    Mock 嵌入模型
    
    用途：模拟文本嵌入向量生成，用于测试
    功能：
        - 支持单文本和批量文本嵌入
        - 提供同步和异步接口
        - 返回固定维度的向量（默认 768 维）
    
    参数：
        dimension: 嵌入向量的维度，默认 768
    """
    
    def __init__(self, dimension: int = 768):
        self.dimension = dimension
    
    async def aembed_query(self, text: str) -> List[float]:
        """
        异步生成查询文本的嵌入向量
        
        参数：
            text: 查询文本
        
        返回：
            固定值的嵌入向量 [0.1, 0.1, ..., 0.1]
        """
        return [0.1] * self.dimension
    
    async def aembed_documents(self, texts: List[str]) -> List[List[float]]:
        """
        异步生成多个文档的嵌入向量
        
        参数：
            texts: 文档文本列表
        
        返回：
            每个文档对应的嵌入向量列表
        """
        return [[0.1] * self.dimension for _ in texts]
    
    def embed_query(self, text: str) -> List[float]:
        """
        同步生成查询文本的嵌入向量
        
        参数：
            text: 查询文本
        
        返回：
            固定值的嵌入向量
        """
        return [0.1] * self.dimension
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """
        同步生成多个文档的嵌入向量
        
        参数：
            texts: 文档文本列表
        
        返回：
            每个文档对应的嵌入向量列表
        """
        return [[0.1] * self.dimension for _ in texts]
