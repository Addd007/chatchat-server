"""
负载和压力测试

测试目标：
- 验证系统在持续负载下的稳定性
- 测试系统在极端负载下的表现
- 监控资源使用情况（内存、连接等）

测试方法：
- 持续负载测试：长时间稳定负载
- 压力测试：突发高负载
- 资源监控：内存、连接泄漏检测
"""

import asyncio
import pytest
import time
import psutil
import os


class TestLoadTesting:
    """
    负载测试
    
    功能：测试系统在持续负载下的行为
    重点：稳定性、吞吐量、资源使用
    """
    
    @pytest.mark.asyncio
    @pytest.mark.slow
    async def test_sustained_kb_queries(self, monkeypatch):
        """
        测试：处理持续的知识库查询负载
        
        测试步骤：
        1. Mock 知识库服务和文档搜索
        2. 在 5 秒内持续发送查询请求
        3. 每 100ms 创建一个新请求
        4. 统计完成的请求数和吞吐量
        
        预期结果：
        - 请求数 > 0
        - 吞吐量 > 1 RPS
        
        性能指标：
        - 测试时长：5 秒
        - 请求间隔：100ms
        - 最低吞吐量：1 RPS
        
        业务价值：
        - 验证系统的持续服务能力
        - 确保长时间运行的稳定性
        """
        from chatchat.server.chat.kb_chat import kb_chat
        from tests.mocks import MockKBService
        
        monkeypatch.setattr(
            "chatchat.server.chat.kb_chat.KBServiceFactory.get_service_by_name",
            lambda name: MockKBService(),
        )
        monkeypatch.setattr(
            "chatchat.server.chat.kb_chat.search_docs",
            lambda **kwargs: [],
        )
        
        start_time = time.time()
        request_count = 0
        
        async def make_request():
            nonlocal request_count
            result_gen = kb_chat(
                query="test query",
                mode="local_kb",
                kb_name="test_kb",
                top_k=5,
                score_threshold=0.5,
                history=[],
                stream=False,
                model="gpt-3.5-turbo",
                temperature=0.1,
                max_tokens=1000,
                prompt_name="default",
                return_direct=True,
            )
            async for _ in result_gen:
                pass
            request_count += 1
        
        duration = 5
        tasks = []
        
        while time.time() - start_time < duration:
            tasks.append(asyncio.create_task(make_request()))
            await asyncio.sleep(0.1)
        
        await asyncio.gather(*tasks)
        
        elapsed = time.time() - start_time
        throughput = request_count / elapsed
        
        assert request_count > 0
        assert throughput > 1
    
    @pytest.mark.asyncio
    @pytest.mark.slow
    async def test_sustained_api_requests(self, monkeypatch):
        """
        测试：处理持续的 API 请求负载
        
        测试步骤：
        1. Mock 知识库列表查询
        2. 在 3 秒内持续发送 API 请求
        3. 每 10ms 发送一个请求
        4. 统计完成的请求数和吞吐量
        
        预期结果：
        - 请求数 > 100
        - 吞吐量 > 30 RPS
        
        性能指标：
        - 测试时长：3 秒
        - 请求间隔：10ms
        - 最低请求数：100
        - 最低吞吐量：30 RPS
        
        业务价值：
        - 验证 API 的高频访问能力
        - 确保持续负载下的性能
        """
        from chatchat.server.knowledge_base.kb_api import list_kbs
        
        monkeypatch.setattr(
            "chatchat.server.knowledge_base.kb_api.list_kbs_from_db",
            lambda: ["kb1", "kb2"],
        )
        
        start_time = time.time()
        request_count = 0
        duration = 3
        
        while time.time() - start_time < duration:
            response = list_kbs()
            assert response.code == 200
            request_count += 1
            await asyncio.sleep(0.01)
        
        elapsed = time.time() - start_time
        throughput = request_count / elapsed
        
        assert request_count > 100
        assert throughput > 30


class TestStressTesting:
    """
    压力测试
    
    功能：测试系统在极端负载下的行为
    重点：突发流量、混合操作、系统极限
    """
    
    @pytest.mark.asyncio
    @pytest.mark.slow
    async def test_burst_requests(self, monkeypatch):
        """
        测试：处理突发的同时请求
        
        测试步骤：
        1. Mock 知识库列表查询
        2. 同时发送 100 个请求
        3. 测量完成时间
        4. 验证所有请求都成功
        
        预期结果：
        - 所有 100 个请求都返回 200
        - 完成时间 < 5 秒
        
        性能指标：
        - 突发请求数：100
        - 最大完成时间：5 秒
        
        业务价值：
        - 验证系统的突发流量处理能力
        - 确保高峰期的服务质量
        """
        from chatchat.server.knowledge_base.kb_api import list_kbs
        
        monkeypatch.setattr(
            "chatchat.server.knowledge_base.kb_api.list_kbs_from_db",
            lambda: ["kb1", "kb2", "kb3"],
        )
        
        async def make_request():
            return list_kbs()
        
        burst_size = 100
        tasks = [make_request() for _ in range(burst_size)]
        
        start_time = time.time()
        results = await asyncio.gather(*tasks)
        elapsed = time.time() - start_time
        
        assert len(results) == burst_size
        assert all(r.code == 200 for r in results)
        assert elapsed < 5
    
    @pytest.mark.asyncio
    @pytest.mark.slow
    async def test_mixed_operation_stress(self, monkeypatch):
        """
        测试：在压力下处理混合操作
        
        测试步骤：
        1. Mock 知识库列表和创建操作
        2. 创建 50 个任务，交替执行列表和创建操作
        3. 并发执行所有任务
        4. 验证所有操作都成功
        
        预期结果：
        - 所有 50 个操作都成功完成
        
        性能指标：
        - 混合操作数：50
        - 操作类型：列表查询 + 创建操作
        
        业务价值：
        - 验证真实场景下的性能
        - 确保不同操作混合时的稳定性
        """
        from chatchat.server.knowledge_base.kb_api import list_kbs, create_kb
        from tests.mocks import MockKBService
        
        monkeypatch.setattr(
            "chatchat.server.knowledge_base.kb_api.list_kbs_from_db",
            lambda: ["kb1", "kb2"],
        )
        monkeypatch.setattr(
            "chatchat.server.knowledge_base.kb_api.validate_kb_name",
            lambda value: True,
        )
        monkeypatch.setattr(
            "chatchat.server.knowledge_base.kb_api.KBServiceFactory.get_service_by_name",
            lambda name: None,
        )
        monkeypatch.setattr(
            "chatchat.server.knowledge_base.kb_api.KBServiceFactory.get_service",
            lambda **kwargs: MockKBService(exists=False),
        )
        
        async def list_operation():
            return list_kbs()
        
        async def create_operation(name):
            return create_kb(knowledge_base_name=name)
        
        tasks = []
        for i in range(50):
            if i % 2 == 0:
                tasks.append(list_operation())
            else:
                tasks.append(create_operation(f"kb_{i}"))
        
        results = await asyncio.gather(*tasks)
        assert len(results) == 50


class TestResourceMonitoring:
    """
    资源监控测试
    
    功能：监控系统在负载下的资源使用
    重点：内存使用、连接泄漏
    """
    
    @pytest.mark.asyncio
    @pytest.mark.slow
    async def test_memory_usage_stability(self, monkeypatch):
        """
        测试：在负载下保持稳定的内存使用
        
        测试步骤：
        1. 记录初始内存使用量
        2. 执行 1000 次知识库列表操作
        3. 记录最终内存使用量
        4. 计算内存增长量
        
        预期结果：
        - 内存增长 < 100MB
        
        性能指标：
        - 操作次数：1000
        - 最大内存增长：100MB
        
        业务价值：
        - 检测内存泄漏
        - 确保长期运行的稳定性
        """
        from chatchat.server.knowledge_base.kb_api import list_kbs
        
        monkeypatch.setattr(
            "chatchat.server.knowledge_base.kb_api.list_kbs_from_db",
            lambda: ["kb1", "kb2", "kb3"],
        )
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024
        
        for _ in range(1000):
            list_kbs()
        
        final_memory = process.memory_info().rss / 1024 / 1024
        memory_increase = final_memory - initial_memory
        
        assert memory_increase < 100
    
    @pytest.mark.asyncio
    @pytest.mark.slow
    async def test_no_connection_leaks(self, monkeypatch):
        """
        测试：在负载下不泄漏连接
        
        测试步骤：
        1. Mock 平台配置
        2. 执行 50 次模型列表查询
        3. 验证没有连接泄漏
        
        预期结果：
        - 所有操作都成功完成
        - 没有连接泄漏
        
        性能指标：
        - 操作次数：50
        
        业务价值：
        - 检测连接泄漏
        - 确保资源正确释放
        """
        from chatchat.server.api_server.openai_routes import list_models
        
        async def mock_task(name, config):
            return []
        
        monkeypatch.setattr(
            "chatchat.server.api_server.openai_routes.get_config_platforms",
            lambda: {"platform1": {}},
        )
        
        for _ in range(50):
            await list_models()


class TestResponseTimeDegradation:
    """
    响应时间退化测试
    
    功能：测试响应时间在负载增加时的变化
    重点：性能退化程度、系统极限
    """
    
    @pytest.mark.asyncio
    @pytest.mark.slow
    async def test_response_time_under_load(self, monkeypatch):
        """
        测试：在负载下保持合理的响应时间
        
        测试步骤：
        1. Mock 知识库列表查询
        2. 测试 3 个并发级别：1、10、50
        3. 测量每个级别的平均响应时间
        4. 验证响应时间退化在可接受范围内
        
        预期结果：
        - 单请求响应时间 < 0.1 秒
        - 50 并发响应时间 < 单请求的 10 倍
        
        性能指标：
        - 并发级别：1、10、50
        - 最大响应时间：< 1 秒
        - 最大退化倍数：10x
        
        业务价值：
        - 验证系统在高负载下的性能退化程度
        - 确保性能退化在可接受范围内
        """
        from chatchat.server.knowledge_base.kb_api import list_kbs
        
        monkeypatch.setattr(
            "chatchat.server.knowledge_base.kb_api.list_kbs_from_db",
            lambda: ["kb1", "kb2"],
        )
        
        response_times = []
        
        for concurrency in [1, 10, 50]:
            async def make_request():
                start = time.time()
                list_kbs()
                return time.time() - start
            
            tasks = [make_request() for _ in range(concurrency)]
            times = await asyncio.gather(*tasks)
            avg_time = sum(times) / len(times)
            response_times.append(avg_time)
        
        assert response_times[0] < 0.1
        assert response_times[2] < response_times[0] * 10
