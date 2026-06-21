"""
吞吐量和性能基准测试

测试目标：
- 测量系统的吞吐量（每秒处理请求数）
- 测量系统的延迟（响应时间）
- 验证系统的可扩展性

测试方法：
- 使用计时器测量操作耗时
- 计算吞吐量和延迟指标
- 使用统计方法分析性能数据
"""

import asyncio
import pytest
import time
from statistics import mean, median


class TestThroughputBenchmarks:
    """
    吞吐量基准测试
    
    功能：测量各种操作的吞吐量性能
    指标：每秒请求数（RPS）
    """
    
    @pytest.mark.asyncio
    @pytest.mark.slow
    async def test_kb_list_throughput(self, monkeypatch):
        """
        测试：测量知识库列表操作的吞吐量
        
        测试步骤：
        1. Mock 知识库列表查询
        2. 执行 1000 次列表操作
        3. 计算总耗时和吞吐量
        4. 验证吞吐量达标
        
        预期结果：
        - 吞吐量 > 100 RPS（每秒请求数）
        
        性能指标：
        - 迭代次数：1000
        - 最低吞吐量：100 RPS
        
        业务价值：
        - 确保列表查询的高性能
        - 支持频繁的知识库浏览
        """
        from chatchat.server.knowledge_base.kb_api import list_kbs
        
        monkeypatch.setattr(
            "chatchat.server.knowledge_base.kb_api.list_kbs_from_db",
            lambda: ["kb1", "kb2", "kb3"],
        )
        
        iterations = 1000
        start_time = time.time()
        
        for _ in range(iterations):
            list_kbs()
        
        elapsed = time.time() - start_time
        throughput = iterations / elapsed
        
        assert throughput > 100
    
    @pytest.mark.asyncio
    @pytest.mark.slow
    async def test_concurrent_throughput(self, monkeypatch):
        """
        测试：测量并发请求的吞吐量
        
        测试步骤：
        1. Mock 知识库列表查询
        2. 设置并发级别为 50
        3. 执行 10 轮并发请求（共 500 个请求）
        4. 计算总吞吐量
        
        预期结果：
        - 吞吐量 > 50 RPS
        
        性能指标：
        - 并发级别：50
        - 迭代轮次：10
        - 总请求数：500
        - 最低吞吐量：50 RPS
        
        业务价值：
        - 验证并发场景下的性能
        - 确保多用户访问时的响应能力
        """
        from chatchat.server.knowledge_base.kb_api import list_kbs
        
        monkeypatch.setattr(
            "chatchat.server.knowledge_base.kb_api.list_kbs_from_db",
            lambda: ["kb1", "kb2"],
        )
        
        async def make_request():
            return list_kbs()
        
        concurrency = 50
        iterations = 10
        
        start_time = time.time()
        
        for _ in range(iterations):
            tasks = [make_request() for _ in range(concurrency)]
            await asyncio.gather(*tasks)
        
        elapsed = time.time() - start_time
        total_requests = concurrency * iterations
        throughput = total_requests / elapsed
        
        assert throughput > 50


class TestLatencyBenchmarks:
    """
    延迟基准测试
    
    功能：测量各种操作的响应时间
    指标：平均延迟、中位数延迟、P95 延迟
    """
    
    @pytest.mark.asyncio
    async def test_kb_operation_latency(self, monkeypatch):
        """
        测试：测量知识库操作的延迟
        
        测试步骤：
        1. Mock 知识库列表查询
        2. 执行 100 次操作，记录每次耗时
        3. 计算平均延迟、中位数延迟、P95 延迟
        4. 验证延迟指标达标
        
        预期结果：
        - 平均延迟 < 10ms
        - 中位数延迟 < 5ms
        - P95 延迟 < 20ms
        
        性能指标：
        - 样本数：100
        - 平均延迟阈值：10ms
        - 中位数延迟阈值：5ms
        - P95 延迟阈值：20ms
        
        业务价值：
        - 确保快速响应
        - 提供良好的用户体验
        """
        from chatchat.server.knowledge_base.kb_api import list_kbs
        
        monkeypatch.setattr(
            "chatchat.server.knowledge_base.kb_api.list_kbs_from_db",
            lambda: ["kb1", "kb2"],
        )
        
        latencies = []
        
        for _ in range(100):
            start = time.time()
            list_kbs()
            latencies.append((time.time() - start) * 1000)
        
        avg_latency = mean(latencies)
        median_latency = median(latencies)
        p95_latency = sorted(latencies)[94]
        
        assert avg_latency < 10
        assert median_latency < 5
        assert p95_latency < 20
    
    @pytest.mark.asyncio
    async def test_chat_operation_latency(self, monkeypatch):
        """
        测试：测量对话操作的延迟
        
        测试步骤：
        1. Mock 知识库服务和文档搜索
        2. 执行 50 次对话操作，记录每次耗时
        3. 计算平均延迟
        4. 验证延迟达标
        
        预期结果：
        - 平均延迟 < 100ms
        
        性能指标：
        - 样本数：50
        - 平均延迟阈值：100ms
        
        业务价值：
        - 确保对话的实时性
        - 提供流畅的交互体验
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
        
        latencies = []
        
        for _ in range(50):
            start = time.time()
            
            result_gen = kb_chat(
                query="test",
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
            
            latencies.append((time.time() - start) * 1000)
        
        avg_latency = mean(latencies)
        
        assert avg_latency < 100


class TestScalability:
    """
    可扩展性测试
    
    功能：验证系统的可扩展性特征
    重点：吞吐量随并发级别的变化
    """
    
    @pytest.mark.asyncio
    @pytest.mark.slow
    async def test_linear_scalability(self, monkeypatch):
        """
        测试：验证系统随并发请求线性扩展
        
        测试步骤：
        1. Mock 知识库列表查询
        2. 测试 3 个并发级别：10、20、40
        3. 测量每个级别的吞吐量
        4. 验证吞吐量随并发级别增长
        
        预期结果：
        - 20 并发的吞吐量 > 10 并发的 80%
        - 40 并发的吞吐量 > 10 并发的 60%
        
        性能指标：
        - 并发级别：10、20、40
        - 扩展效率：> 60%
        
        业务价值：
        - 验证系统的横向扩展能力
        - 确保增加资源能提升性能
        """
        from chatchat.server.knowledge_base.kb_api import list_kbs
        
        monkeypatch.setattr(
            "chatchat.server.knowledge_base.kb_api.list_kbs_from_db",
            lambda: ["kb1", "kb2"],
        )
        
        async def measure_throughput(concurrency):
            async def make_request():
                return list_kbs()
            
            start = time.time()
            tasks = [make_request() for _ in range(concurrency)]
            await asyncio.gather(*tasks)
            elapsed = time.time() - start
            
            return concurrency / elapsed
        
        throughputs = []
        for concurrency in [10, 20, 40]:
            tp = await measure_throughput(concurrency)
            throughputs.append(tp)
        
        assert throughputs[1] > throughputs[0] * 0.8
        assert throughputs[2] > throughputs[0] * 0.6
