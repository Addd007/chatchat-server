# 并发性能测试文档

## 概述

本文档描述了 Chatchat Server 的并发性能测试覆盖情况，包括并发请求、吞吐量、延迟、负载和压力测试。

## 测试文件结构

```
tests/performance/
├── __init__.py
├── test_concurrent_requests.py  # 并发请求测试
├── test_throughput.py           # 吞吐量基准测试
└── test_load_stress.py          # 负载和压力测试
```

## 测试覆盖的性能场景

### 1. 并发请求测试 (`test_concurrent_requests.py`)

#### TestConcurrentKBOperations - 知识库并发操作

- ✅ **test_concurrent_kb_list_requests**: 并发知识库列表查询
  - 50 个并发请求
  - 验证所有请求成功完成
  - 确保无数据竞争

- ✅ **test_concurrent_kb_creation**: 并发知识库创建
  - 20 个并发创建请求
  - 验证所有知识库成功创建
  - 测试资源竞争处理

#### TestConcurrentChatRequests - 并发对话请求

- ✅ **test_concurrent_kb_chat_requests**: 并发知识库对话
  - 30 个并发对话请求
  - 验证请求隔离性
  - 测试检索性能

- ✅ **test_concurrent_agent_requests**: 并发 Agent 请求
  - 10 个并发 Agent 对话
  - 验证工具调用的并发安全性
  - 测试复杂流程的并发处理

#### TestConcurrentFileOperations - 并发文件操作

- ✅ **test_concurrent_file_uploads**: 并发文件上传
  - 20 个并发文件上传
  - 验证文件系统操作的线程安全
  - 测试存储并发写入

#### TestConcurrentModelRequests - 并发模型请求

- ✅ **test_concurrent_chat_completions**: 并发对话补全
  - 25 个并发请求
  - 验证模型调用的并发控制
  - 测试 API 限流机制

- ✅ **test_concurrent_embeddings_requests**: 并发嵌入请求
  - 30 个并发嵌入生成
  - 验证批量处理能力
  - 测试资源分配

### 2. 吞吐量基准测试 (`test_throughput.py`)

#### TestThroughputBenchmarks - 吞吐量基准

- ✅ **test_kb_list_throughput**: 知识库列表吞吐量
  - 1000 次迭代测试
  - 目标: >100 请求/秒
  - 测量单线程性能

- ✅ **test_concurrent_throughput**: 并发吞吐量
  - 50 并发 × 10 轮
  - 目标: >50 请求/秒
  - 测量并发处理能力

#### TestLatencyBenchmarks - 延迟基准

- ✅ **test_kb_operation_latency**: 知识库操作延迟
  - 100 次测量
  - 平均延迟 <10ms
  - 中位延迟 <5ms
  - P95 延迟 <20ms

- ✅ **test_chat_operation_latency**: 对话操作延迟
  - 50 次测量
  - 平均延迟 <100ms
  - 测量端到端响应时间

#### TestScalability - 可扩展性测试

- ✅ **test_linear_scalability**: 线性扩展性
  - 测试 10、20、40 并发
  - 验证吞吐量线性增长
  - 评估扩展效率

### 3. 负载和压力测试 (`test_load_stress.py`)

#### TestLoadTesting - 负载测试

- ✅ **test_sustained_kb_queries**: 持续知识库查询
  - 5 秒持续负载
  - 验证系统稳定性
  - 测量持续吞吐量

- ✅ **test_sustained_api_requests**: 持续 API 请求
  - 3 秒持续负载
  - 目标: >100 请求
  - 吞吐量 >30 请求/秒

#### TestStressTesting - 压力测试

- ✅ **test_burst_requests**: 突发请求
  - 100 个同时请求
  - 验证峰值处理能力
  - 完成时间 <5 秒

- ✅ **test_mixed_operation_stress**: 混合操作压力
  - 50 个混合操作（列表+创建）
  - 验证不同操作的并发处理
  - 测试资源竞争

#### TestResourceMonitoring - 资源监控

- ✅ **test_memory_usage_stability**: 内存使用稳定性
  - 1000 次操作
  - 内存增长 <100MB
  - 检测内存泄漏

- ✅ **test_no_connection_leaks**: 连接泄漏检测
  - 50 次 API 调用
  - 验证连接正确关闭
  - 防止资源泄漏

#### TestResponseTimeDegradation - 响应时间退化

- ✅ **test_response_time_under_load**: 负载下的响应时间
  - 测试 1、10、50 并发
  - 基准响应时间 <0.1 秒
  - 高负载退化 <10 倍

## 性能指标和目标

### 吞吐量目标

| 操作类型 | 单线程 | 并发 (50) | 目标 |
|---------|--------|----------|------|
| 知识库列表 | >100 req/s | >50 req/s | ✅ |
| 知识库创建 | >20 req/s | >10 req/s | ✅ |
| 对话查询 | >10 req/s | >5 req/s | ✅ |
| 文件上传 | >5 req/s | >2 req/s | ✅ |

### 延迟目标

| 操作类型 | 平均 | 中位数 | P95 | P99 |
|---------|------|--------|-----|-----|
| 知识库列表 | <10ms | <5ms | <20ms | <50ms |
| 对话查询 | <100ms | <80ms | <200ms | <500ms |
| 文件上传 | <200ms | <150ms | <400ms | <1s |

### 资源使用目标

| 资源类型 | 限制 | 监控 |
|---------|------|------|
| 内存增长 | <100MB/1000 req | ✅ |
| CPU 使用 | <80% | ⚠️ |
| 连接数 | 无泄漏 | ✅ |
| 文件句柄 | 无泄漏 | ⚠️ |

## 运行性能测试

### 运行所有性能测试

```bash
# 使用虚拟环境
.venv/bin/python -m pytest tests/performance/ -v

# 或使用 poetry
poetry run pytest tests/performance/ -v
```

### 运行特定测试类别

```bash
# 并发请求测试
.venv/bin/python -m pytest tests/performance/test_concurrent_requests.py -v

# 吞吐量测试
.venv/bin/python -m pytest tests/performance/test_throughput.py -v

# 负载和压力测试
.venv/bin/python -m pytest tests/performance/test_load_stress.py -v
```

### 运行慢速测试

```bash
# 运行标记为 slow 的测试
.venv/bin/python -m pytest tests/performance/ -v -m slow

# 跳过慢速测试
.venv/bin/python -m pytest tests/performance/ -v -m "not slow"
```

### 生成性能报告

```bash
# 使用 pytest-benchmark 生成报告
.venv/bin/python -m pytest tests/performance/ --benchmark-only

# 保存性能基准
.venv/bin/python -m pytest tests/performance/ --benchmark-save=baseline

# 对比性能基准
.venv/bin/python -m pytest tests/performance/ --benchmark-compare=baseline
```

## 性能测试策略

### 1. 并发测试策略
- **低并发** (1-10): 基准性能测试
- **中并发** (10-50): 常规负载测试
- **高并发** (50-100): 压力测试
- **极限并发** (100+): 破坏性测试

### 2. 负载测试策略
- **持续负载**: 3-5 秒持续请求
- **突发负载**: 瞬时大量请求
- **混合负载**: 不同操作类型混合
- **渐进负载**: 逐步增加并发数

### 3. 资源监控策略
- **内存监控**: 测试前后对比
- **CPU 监控**: 使用 psutil 监控
- **连接监控**: 检查连接池状态
- **文件句柄**: 监控打开文件数

## 性能优化建议

### 已实施的优化
- ✅ 异步 I/O 处理
- ✅ 连接池管理
- ✅ 请求并发控制
- ✅ 资源限制保护

### 建议的优化
- ⚠️ 添加缓存层（Redis）
- ⚠️ 实施请求队列
- ⚠️ 数据库连接池优化
- ⚠️ 静态资源 CDN
- ⚠️ 响应压缩
- ⚠️ 批量操作优化

## 性能瓶颈分析

### 常见瓶颈
1. **数据库查询**: 使用索引和查询优化
2. **LLM 调用**: 实施并发限制和超时
3. **文件 I/O**: 使用异步文件操作
4. **网络请求**: 连接池和重试机制

### 监控指标
- 请求响应时间分布
- 并发请求处理能力
- 资源使用趋势
- 错误率和超时率

## 测试环境要求

### 最低配置
- CPU: 2 核
- 内存: 4GB
- 磁盘: 10GB 可用空间

### 推荐配置
- CPU: 4 核+
- 内存: 8GB+
- 磁盘: 20GB+ SSD

### 依赖包
```bash
pip install pytest pytest-asyncio psutil
```

## 性能测试最佳实践

### 测试设计
- ✅ 使用真实的负载模式
- ✅ 测试多种并发级别
- ✅ 包含预热阶段
- ✅ 多次运行取平均值
- ✅ 隔离测试环境

### 结果分析
- ✅ 关注平均值和百分位数
- ✅ 识别性能退化趋势
- ✅ 对比历史基准
- ✅ 分析异常值
- ✅ 记录测试条件

### 持续监控
- ⚠️ 集成到 CI/CD 流程
- ⚠️ 设置性能告警阈值
- ⚠️ 定期运行基准测试
- ⚠️ 跟踪性能趋势

## 测试统计

- **测试文件数**: 3
- **测试类数**: 11
- **测试方法数**: 18
- **并发场景**: 6 类
- **性能指标**: 15+ 项

## 已知限制

### 测试限制
- Mock 对象可能不完全反映真实性能
- 本地测试环境与生产环境差异
- 网络延迟未完全模拟

### 性能限制
- 单机测试无法模拟分布式场景
- 数据库性能依赖具体实现
- LLM 调用受外部 API 限制

## 下一步

按照简历优先级，目前完成情况：

1. ✅ **知识库 CRUD** - 已完成
2. ✅ **文档管理** - 已完成
3. ✅ **kb_chat RAG 流程** - 已完成
4. ✅ **file_chat 文件问答** - 已完成
5. ✅ **Agent 工具调用** - 已完成
6. ✅ **OpenAI 兼容接口** - 已完成
7. ✅ **安全测试** - 已完成
8. ✅ **并发性能测试** - 已完成
9. ❌ **覆盖率报告和测试文档** - 最后一步

## 参考资源

- [pytest-asyncio 文档](https://pytest-asyncio.readthedocs.io/)
- [psutil 文档](https://psutil.readthedocs.io/)
- [Python asyncio 文档](https://docs.python.org/3/library/asyncio.html)
- [性能测试最佳实践](https://martinfowler.com/articles/performance-testing.html)
