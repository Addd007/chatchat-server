"""
Mock 服务类

用途：在测试中模拟各种服务组件
功能：提供文档、向量存储、知识库服务、工具的模拟实现
"""

from typing import Any, Dict, List, Optional, Tuple


class MockDocument:
    """
    Mock 文档对象
    
    用途：模拟文档数据结构
    功能：
        - 存储文档内容和元数据
        - 提供字典转换方法
    
    参数：
        page_content: 文档内容
        metadata: 文档元数据（如来源、页码等）
    """
    
    def __init__(self, page_content: str, metadata: Optional[Dict] = None):
        self.page_content = page_content
        self.metadata = metadata or {}
    
    def dict(self):
        """
        将文档转换为字典格式
        
        返回：
            包含 page_content 和 metadata 的字典
        """
        return {
            "page_content": self.page_content,
            "metadata": self.metadata
        }


class MockVectorStore:
    """
    Mock 向量存储
    
    用途：模拟向量数据库的搜索和存储功能
    功能：
        - 模拟相似度搜索
        - 模拟文档添加
    
    参数：
        documents: 预设的文档列表（文档和相似度分数的元组）
    """
    
    def __init__(self, documents: Optional[List[Tuple[MockDocument, float]]] = None):
        self.documents = documents or []
    
    def similarity_search_with_score_by_vector(
        self, 
        embedding: List[float], 
        k: int, 
        score_threshold: float = 0.0
    ) -> List[Tuple[MockDocument, float]]:
        """
        根据向量进行相似度搜索
        
        参数：
            embedding: 查询向量
            k: 返回的文档数量
            score_threshold: 相似度阈值
        
        返回：
            前 k 个文档及其相似度分数
        """
        return self.documents[:k]
    
    def add_documents(self, documents: List[Any]) -> None:
        """
        添加文档到向量存储
        
        参数：
            documents: 要添加的文档列表
        
        注：Mock 实现不实际存储文档
        """
        pass


class MockKBService:
    """
    Mock 知识库服务
    
    用途：模拟知识库的 CRUD 操作
    功能：
        - 模拟知识库创建、删除
        - 模拟向量存储清理
        - 跟踪操作状态
    
    参数：
        exists: 知识库是否存在
        create_success: 创建操作是否成功
        delete_success: 删除操作是否成功
    """
    
    def __init__(
        self,
        exists: bool = True,
        create_success: bool = True,
        delete_success: bool = True
    ):
        self.exists = exists
        self.create_success = create_success
        self.delete_success = delete_success
        self.created = False
        self.cleared = False
        self.dropped = False
    
    def check_embed_model(self) -> Tuple[bool, str]:
        """
        检查嵌入模型是否有效
        
        返回：
            (是否有效, 错误消息)
        """
        return True, ""
    
    def create_kb(self) -> bool:
        """
        创建知识库
        
        返回：
            True 表示创建成功
        
        异常：
            RuntimeError: 当 create_success=False 时抛出
        """
        if not self.create_success:
            raise RuntimeError("Failed to create KB")
        self.created = True
        return True
    
    def clear_vs(self) -> bool:
        """
        清空向量存储
        
        返回：
            True 表示清空成功
        
        异常：
            RuntimeError: 当 delete_success=False 时抛出
        """
        if not self.delete_success:
            raise RuntimeError("Failed to clear VS")
        self.cleared = True
        return True
    
    def drop_kb(self) -> bool:
        """
        删除知识库
        
        返回：
            delete_success 的值
        """
        self.dropped = True
        return self.delete_success


class MockTool:
    """
    Mock 工具
    
    用途：模拟 Agent 工具的调用
    功能：
        - 提供同步和异步调用接口
        - 返回预设的结果
        - 模拟工具元数据（名称、描述、参数）
    
    参数：
        name: 工具名称
        result: 预设的返回结果
    """
    
    def __init__(self, name: str = "mock_tool", result: Any = None):
        self.name = name
        self.title = f"Mock {name}"
        self.description = f"Mock tool: {name}"
        self.args = {"type": "object", "properties": {}}
        self.result = result or {"status": "success"}
    
    async def ainvoke(self, tool_input: Dict[str, Any]) -> Any:
        """
        异步调用工具
        
        参数：
            tool_input: 工具输入参数
        
        返回：
            预设的结果
        """
        return self.result
    
    def invoke(self, tool_input: Dict[str, Any]) -> Any:
        """
        同步调用工具
        
        参数：
            tool_input: 工具输入参数
        
        返回：
            预设的结果
        """
        return self.result
