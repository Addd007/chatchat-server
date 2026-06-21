"""
知识库完整工作流集成测试

测试目标:
- 验证知识库从创建到删除的完整生命周期
- 测试文档上传、检索、删除等核心功能
- 确保各个组件协同工作正常

测试方法:
- 使用真实的应用实例和数据库
- 执行完整的业务流程
- 验证端到端的功能正确性
"""

import pytest
from httpx import AsyncClient
import asyncio


class TestKnowledgeBaseLifecycle:
    """
    测试知识库完整生命周期
    
    功能: 验证知识库从创建到删除的完整流程
    场景: 模拟真实用户操作知识库的完整过程
    """
    
    @pytest.mark.asyncio
    async def test_create_list_delete_kb_workflow(self, integration_client: AsyncClient):
        """
        测试: 知识库创建→列表查询→删除的完整流程
        
        测试步骤:
        1. 获取初始知识库列表
        2. 创建新的测试知识库
        3. 验证知识库已创建成功
        4. 再次获取列表,确认新知识库存在
        5. 删除测试知识库
        6. 验证知识库已删除
        
        预期结果:
        - 创建成功返回 200
        - 列表中包含新创建的知识库
        - 删除成功返回 200
        - 删除后列表中不再包含该知识库
        
        业务价值:
        - 确保知识库基础 CRUD 功能正常
        - 验证数据一致性
        """
        kb_name = "test_integration_kb"
        
        # 1. 获取初始知识库列表
        response = await integration_client.get("/knowledge_base/list_knowledge_bases")
        assert response.status_code == 200
        initial_kbs = response.json()["data"]
        initial_kb_names = [kb["kb_name"] for kb in initial_kbs]
        
        # 确保测试知识库不存在
        if kb_name in initial_kb_names:
            await integration_client.post(
                "/knowledge_base/delete_knowledge_base",
                json={"knowledge_base_name": kb_name}
            )
        
        # 2. 创建新知识库
        create_response = await integration_client.post(
            "/knowledge_base/create_knowledge_base",
            json={
                "knowledge_base_name": kb_name,
                "vector_store_type": "faiss",
                "kb_info": "集成测试用知识库"
            }
        )
        
        assert create_response.status_code == 200
        create_data = create_response.json()
        assert create_data["code"] == 200
        assert kb_name in create_data["msg"]
        
        # 3. 验证知识库已创建 - 获取更新后的列表
        list_response = await integration_client.get("/knowledge_base/list_knowledge_bases")
        assert list_response.status_code == 200
        updated_kbs = list_response.json()["data"]
        updated_kb_names = [kb["kb_name"] for kb in updated_kbs]
        
        assert kb_name in updated_kb_names
        assert len(updated_kbs) == len(initial_kbs) + 1
        
        # 4. 删除知识库
        delete_response = await integration_client.post(
            "/knowledge_base/delete_knowledge_base",
            json={"knowledge_base_name": kb_name}
        )
        
        assert delete_response.status_code == 200
        delete_data = delete_response.json()
        assert delete_data["code"] == 200
        assert "成功删除" in delete_data["msg"]
        
        # 5. 验证知识库已删除
        final_response = await integration_client.get("/knowledge_base/list_knowledge_bases")
        assert final_response.status_code == 200
        final_kbs = final_response.json()["data"]
        final_kb_names = [kb["kb_name"] for kb in final_kbs]
        
        assert kb_name not in final_kb_names
        assert len(final_kbs) == len(initial_kbs)


class TestKnowledgeBaseDocumentWorkflow:
    """
    测试知识库文档操作完整流程
    
    功能: 验证文档上传、列表、搜索、删除等操作
    场景: 模拟用户管理知识库文档的完整过程
    """
    
    @pytest.fixture
    async def test_kb(self, integration_client: AsyncClient):
        """
        创建测试用知识库
        
        用途: 为文档操作测试提供知识库环境
        清理: 测试结束后自动删除
        """
        kb_name = "test_doc_workflow_kb"
        
        # 创建知识库
        await integration_client.post(
            "/knowledge_base/create_knowledge_base",
            json={
                "knowledge_base_name": kb_name,
                "vector_store_type": "faiss",
                "kb_info": "文档测试知识库"
            }
        )
        
        yield kb_name
        
        # 清理: 删除知识库
        await integration_client.post(
            "/knowledge_base/delete_knowledge_base",
            json={"knowledge_base_name": kb_name}
        )
    
    @pytest.mark.asyncio
    async def test_upload_list_delete_docs_workflow(
        self, 
        integration_client: AsyncClient,
        test_kb: str
    ):
        """
        测试: 文档上传→列表查询→删除的完整流程
        
        测试步骤:
        1. 上传测试文档到知识库
        2. 获取文档列表,验证上传成功
        3. 搜索文档内容
        4. 删除文档
        5. 验证文档已删除
        
        预期结果:
        - 文档上传成功
        - 列表中包含上传的文档
        - 可以搜索到文档内容
        - 删除后文档不再存在
        
        业务价值:
        - 确保文档管理功能完整可用
        - 验证向量化和检索流程
        """
        kb_name = test_kb
        
        # 1. 上传文档
        test_content = "这是一个集成测试文档。内容包含知识库、向量检索等关键词。"
        files = {
            "files": ("test_doc.txt", test_content.encode(), "text/plain")
        }
        
        upload_response = await integration_client.post(
            f"/knowledge_base/upload_docs",
            data={"knowledge_base_name": kb_name},
            files=files
        )
        
        assert upload_response.status_code == 200
        upload_data = upload_response.json()
        assert upload_data["code"] == 200
        
        # 等待文档处理完成
        await asyncio.sleep(2)
        
        # 2. 获取文档列表
        list_response = await integration_client.get(
            f"/knowledge_base/list_files",
            params={"knowledge_base_name": kb_name}
        )
        
        assert list_response.status_code == 200
        list_data = list_response.json()
        assert list_data["code"] == 200
        assert len(list_data["data"]) > 0
        
        doc_names = [doc["file_name"] for doc in list_data["data"]]
        assert "test_doc.txt" in doc_names
        
        # 3. 搜索文档内容
        search_response = await integration_client.post(
            f"/knowledge_base/search_docs",
            json={
                "knowledge_base_name": kb_name,
                "query": "集成测试",
                "top_k": 3
            }
        )
        
        assert search_response.status_code == 200
        search_data = search_response.json()
        assert len(search_data) > 0
        
        # 验证搜索结果包含相关内容
        found_content = any("集成测试" in doc.get("page_content", "") for doc in search_data)
        assert found_content
        
        # 4. 删除文档
        delete_response = await integration_client.post(
            f"/knowledge_base/delete_docs",
            json={
                "knowledge_base_name": kb_name,
                "file_names": ["test_doc.txt"]
            }
        )
        
        assert delete_response.status_code == 200
        delete_data = delete_response.json()
        assert delete_data["code"] == 200
        
        # 5. 验证文档已删除
        final_list_response = await integration_client.get(
            f"/knowledge_base/list_files",
            params={"knowledge_base_name": kb_name}
        )
        
        assert final_list_response.status_code == 200
        final_list_data = final_list_response.json()
        final_doc_names = [doc["file_name"] for doc in final_list_data["data"]]
        assert "test_doc.txt" not in final_doc_names


class TestKnowledgeBaseErrorHandling:
    """
    测试知识库错误处理
    
    功能: 验证各种异常场景的处理
    场景: 模拟用户的错误操作
    """
    
    @pytest.mark.asyncio
    async def test_create_duplicate_kb(self, integration_client: AsyncClient):
        """
        测试: 创建重复名称的知识库
        
        预期结果: 返回错误信息,提示知识库已存在
        """
        kb_name = "test_duplicate_kb"
        
        # 创建第一个知识库
        response1 = await integration_client.post(
            "/knowledge_base/create_knowledge_base",
            json={"knowledge_base_name": kb_name}
        )
        assert response1.status_code == 200
        
        # 尝试创建同名知识库
        response2 = await integration_client.post(
            "/knowledge_base/create_knowledge_base",
            json={"knowledge_base_name": kb_name}
        )
        
        assert response2.status_code == 200
        data = response2.json()
        assert data["code"] == 404
        assert "已存在" in data["msg"]
        
        # 清理
        await integration_client.post(
            "/knowledge_base/delete_knowledge_base",
            json={"knowledge_base_name": kb_name}
        )
    
    @pytest.mark.asyncio
    async def test_delete_nonexistent_kb(self, integration_client: AsyncClient):
        """
        测试: 删除不存在的知识库
        
        预期结果: 返回错误信息,提示知识库不存在
        """
        response = await integration_client.post(
            "/knowledge_base/delete_knowledge_base",
            json={"knowledge_base_name": "nonexistent_kb_12345"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 404
        assert "未找到" in data["msg"]
    
    @pytest.mark.asyncio
    async def test_create_kb_with_invalid_name(self, integration_client: AsyncClient):
        """
        测试: 使用非法名称创建知识库
        
        预期结果: 返回错误信息,拒绝创建
        """
        invalid_names = [
            "",
            "   ",
            "../etc/passwd",
            "kb;drop table",
        ]
        
        for invalid_name in invalid_names:
            response = await integration_client.post(
                "/knowledge_base/create_knowledge_base",
                json={"knowledge_base_name": invalid_name}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["code"] in [403, 404]


class TestKnowledgeBaseConcurrency:
    """
    测试知识库并发操作
    
    功能: 验证并发场景下的数据一致性
    场景: 模拟多用户同时操作
    """
    
    @pytest.mark.asyncio
    async def test_concurrent_kb_creation(self, integration_client: AsyncClient):
        """
        测试: 并发创建多个知识库
        
        测试步骤:
        1. 同时创建多个不同名称的知识库
        2. 验证所有知识库都创建成功
        3. 清理测试数据
        
        预期结果:
        - 所有知识库都能成功创建
        - 没有数据冲突或丢失
        
        业务价值:
        - 确保系统支持多用户并发操作
        """
        kb_names = [f"test_concurrent_kb_{i}" for i in range(5)]
        
        # 并发创建知识库
        tasks = [
            integration_client.post(
                "/knowledge_base/create_knowledge_base",
                json={"knowledge_base_name": name}
            )
            for name in kb_names
        ]
        
        responses = await asyncio.gather(*tasks)
        
        # 验证所有创建都成功
        for response in responses:
            assert response.status_code == 200
            data = response.json()
            assert data["code"] == 200
        
        # 验证所有知识库都存在
        list_response = await integration_client.get("/knowledge_base/list_knowledge_bases")
        all_kbs = list_response.json()["data"]
        all_kb_names = [kb["kb_name"] for kb in all_kbs]
        
        for name in kb_names:
            assert name in all_kb_names
        
        # 清理: 并发删除所有测试知识库
        delete_tasks = [
            integration_client.post(
                "/knowledge_base/delete_knowledge_base",
                json={"knowledge_base_name": name}
            )
            for name in kb_names
        ]
        
        await asyncio.gather(*delete_tasks)
    
    @pytest.mark.asyncio
    async def test_concurrent_document_operations(self, integration_client: AsyncClient):
        """
        测试: 并发文档操作
        
        测试步骤:
        1. 创建测试知识库
        2. 并发上传多个文档
        3. 验证所有文档都上传成功
        4. 清理测试数据
        
        预期结果:
        - 所有文档都能成功上传
        - 没有数据丢失或损坏
        """
        kb_name = "test_concurrent_docs_kb"
        
        # 创建知识库
        await integration_client.post(
            "/knowledge_base/create_knowledge_base",
            json={"knowledge_base_name": kb_name}
        )
        
        # 并发上传文档
        upload_tasks = []
        for i in range(3):
            content = f"测试文档 {i} 的内容"
            files = {
                "files": (f"test_doc_{i}.txt", content.encode(), "text/plain")
            }
            task = integration_client.post(
                f"/knowledge_base/upload_docs",
                data={"knowledge_base_name": kb_name},
                files=files
            )
            upload_tasks.append(task)
        
        responses = await asyncio.gather(*upload_tasks)
        
        # 验证所有上传都成功
        for response in responses:
            assert response.status_code == 200
            data = response.json()
            assert data["code"] == 200
        
        # 等待处理完成
        await asyncio.sleep(2)
        
        # 验证所有文档都存在
        list_response = await integration_client.get(
            f"/knowledge_base/list_files",
            params={"knowledge_base_name": kb_name}
        )
        
        list_data = list_response.json()
        assert len(list_data["data"]) >= 3
        
        # 清理
        await integration_client.post(
            "/knowledge_base/delete_knowledge_base",
            json={"knowledge_base_name": kb_name}
        )
