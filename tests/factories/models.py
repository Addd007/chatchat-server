"""
测试数据工厂 - 模型相关

用途：创建测试中使用的模型数据
功能：提供知识库和文档的测试数据构建方法
"""

from typing import Any, Dict, Optional


class KnowledgeBaseFactory:
    """
    知识库测试数据工厂
    
    用途：创建知识库相关的测试数据
    功能：生成符合知识库 API 要求的数据结构
    """
    
    @staticmethod
    def build(
        name: str = "test_kb",
        vs_type: str = "faiss",
        embed_model: str = "test-embedding",
        kb_info: str = "Test knowledge base",
        **kwargs
    ) -> Dict[str, Any]:
        """
        构建知识库测试数据
        
        参数：
            name: 知识库名称
            vs_type: 向量存储类型（如 faiss、milvus）
            embed_model: 嵌入模型名称
            kb_info: 知识库描述信息
            **kwargs: 其他自定义字段
        
        返回：
            知识库数据字典
        """
        return {
            "knowledge_base_name": name,
            "vector_store_type": vs_type,
            "embed_model": embed_model,
            "kb_info": kb_info,
            **kwargs
        }


class DocumentFactory:
    """
    文档测试数据工厂
    
    用途：创建文档相关的测试数据
    功能：
        - 生成单个文档数据
        - 批量生成文档列表
    """
    
    @staticmethod
    def build(
        page_content: str = "Test document content",
        source: str = "test.txt",
        score: float = 0.9,
        **metadata
    ) -> Dict[str, Any]:
        """
        构建单个文档测试数据
        
        参数：
            page_content: 文档内容
            source: 文档来源（文件名或 URL）
            score: 相似度分数（用于搜索结果）
            **metadata: 其他元数据字段
        
        返回：
            文档数据字典
        """
        return {
            "page_content": page_content,
            "metadata": {
                "source": source,
                **metadata
            },
            "score": score
        }
    
    @staticmethod
    def build_list(count: int = 3, **kwargs) -> list:
        """
        批量构建文档测试数据
        
        参数：
            count: 要生成的文档数量
            **kwargs: 传递给 build() 的参数
        
        返回：
            文档数据列表
        """
        return [
            DocumentFactory.build(
                page_content=f"Document {i} content",
                source=f"doc{i}.txt",
                **kwargs
            )
            for i in range(count)
        ]
