# 集成测试完整指南

## 概述

集成测试验证多个组件协同工作的完整业务流程,确保系统端到端功能正常。

## 测试结构

```
tests/integration/
├── api/                    # API 基础测试
│   ├── test_basic.py      # 基础路由测试
├── knowledge_base/         # 知识库集成测试
│   ├── test_kb_workflow.py # 知识库完整工作流
├── chat/                   # 对话集成测试
│   ├── test_kb_chat_workflow.py      # 知识库对话
│   ├── test_file_chat_workflow.py    # 文件对话
│   ├── test_openai_chat_workflow.py  # OpenAI 兼容对话
├── agent/                  # Agent 集成测试
│   ├── test_tool_workflow.py         # 工具调用
├── openai/                 # OpenAI API 集成测试
│   ├── test_openai_api_workflow.py   # OpenAI 兼容接口
└── conftest.py            # 集成测试配置
```

## 核心测试场景

### 1. 知识库完整工作流 ✅

**文件**: `tests/integration/knowledge_base/test_kb_workflow.py`

**测试场景**:
- 知识库生命周期 (创建→列表→删除)
- 文档操作流程 (上传→列表→搜索→删除)
- 错误处理 (重复创建、删除不存在的知识库)
- 并发操作 (并发创建知识库、并发上传文档)

**测试类**:
- `TestKnowledgeBaseLifecycle` - 知识库生命周期
- `TestKnowledgeBaseDocumentWorkflow` - 文档操作流程
- `TestKnowledgeBaseErrorHandling` - 错误处理
- `TestKnowledgeBaseConcurrency` - 并发测试

**运行命令**:
```bash
pytest tests/integration/knowledge_base/ -v
```

### 2. 知识库对话工作流 ✅

**文件**: `tests/integration/chat/test_kb_chat_workflow.py`

**测试场景**:
- 非流式对话
- 流式对话
- 带对话历史的多轮对话
- 错误处理 (不存在的知识库、空查询)
- 并发对话请求

**测试类**:
- `TestKnowledgeBaseChatWorkflow` - 知识库对话流程
- `TestChatErrorHandling` - 错误处理
- `TestChatConcurrency` - 并发测试

**运行命令**:
```bash
pytest tests/integration/chat/test_kb_chat_workflow.py -v
```

### 3. 文件对话工作流 ✅

**文件**: `tests/integration/chat/test_file_chat_workflow.py`

**测试场景**:
- 单文件上传和对话
- 多文件上传和对话
- 临时知识库管理

**测试类**:
- `TestFileChatWorkflow` - 文件对话流程

**运行命令**:
```bash
pytest tests/integration/chat/test_file_chat_workflow.py -v
```

### 4. OpenAI 兼容对话接口 ✅

**文件**: `tests/integration/chat/test_openai_chat_workflow.py`

**测试场景**:
- OpenAI 格式的知识库对话
- 流式响应
- 系统消息处理

**测试类**:
- `TestOpenAIChatCompletionsWorkflow` - OpenAI 对话流程

**运行命令**:
```bash
pytest tests/integration/chat/test_openai_chat_workflow.py -v
```

### 5. OpenAI 兼容 API 工作流 ✅

**文件**: `tests/integration/openai/test_openai_api_workflow.py`

**测试场景**:
- 模型列表查询
- 对话补全 (非流式、流式、系统消息)
- 嵌入向量生成 (单个、批量)
- 错误处理
- 并发请求

**测试类**:
- `TestOpenAIModelsWorkflow` - 模型列表
- `TestOpenAIChatCompletionsWorkflow` - 对话补全
- `TestOpenAIEmbeddingsWorkflow` - 嵌入向量
- `TestOpenAIErrorHandling` - 错误处理
- `TestOpenAIConcurrency` - 并发测试

**运行命令**:
```bash
pytest tests/integration/openai/ -v
```

### 6. 工具调用工作流 ✅

**文件**: `tests/integration/agent/test_tool_workflow.py`

**测试场景**:
- 工具列表查询
- 工具调用执行
- 错误处理 (不存在的工具、无效参数)
- 并发工具调用

**测试类**:
- `TestToolListWorkflow` - 工具列表
- `TestToolCallWorkflow` - 工具调用
- `TestToolConcurrency` - 并发测试

**运行命令**:
```bash
pytest tests/integration/agent/ -v
```

## 运行测试

### 运行所有集成测试
```bash
pytest tests/integration/ -v
```

### 运行特定模块
```bash
# 知识库测试
pytest tests/integration/knowledge_base/ -v

# 对话测试
pytest tests/integration/chat/ -v

# OpenAI 接口测试
pytest tests/integration/openai/ -v

# Agent 测试
pytest tests/integration/agent/ -v
```

### 跳过慢速测试
```bash
pytest tests/integration/ -v -m "not slow"
```

### 生成覆盖率报告
```bash
pytest tests/integration/ --cov=chatchat --cov-report=html
```

## 测试特点

### 真实环境
- 使用真实的应用实例
- 连接实际的数据库和服务
- 执行完整的业务流程

### 端到端验证
- 测试完整的用户场景
- 验证组件间的协作
- 确保数据一致性

### 并发测试
- 模拟多用户场景
- 验证资源管理
- 检测竞态条件

### 错误处理
- 测试异常场景
- 验证错误消息
- 确保系统稳定性

## 编写集成测试指南

### 1. 使用 Fixture 管理测试环境

```python
@pytest.fixture
async def test_kb(self, integration_client: AsyncClient):
    """创建测试知识库"""
    kb_name = "test_kb"
    
    # 创建资源
    await integration_client.post(
        "/knowledge_base/create_knowledge_base",
        json={"knowledge_base_name": kb_name}
    )
    
    yield kb_name
    
    # 清理资源
    await integration_client.post(
        "/knowledge_base/delete_knowledge_base",
        json={"knowledge_base_name": kb_name}
    )
```

### 2. 测试完整流程

```python
async def test_complete_workflow(self, integration_client):
    # 1. 创建资源
    create_response = await integration_client.post(...)
    assert create_response.status_code == 200
    
    # 2. 使用资源
    use_response = await integration_client.get(...)
    assert use_response.status_code == 200
    
    # 3. 验证结果
    assert "expected" in use_response.json()
    
    # 4. 清理资源
    delete_response = await integration_client.delete(...)
    assert delete_response.status_code == 200
```

### 3. 等待异步操作完成

```python
# 上传文档后等待处理
await integration_client.post("/upload_docs", ...)
await asyncio.sleep(2)  # 等待向量化完成
```

### 4. 测试并发场景

```python
tasks = [
    integration_client.post(...) 
    for i in range(10)
]
responses = await asyncio.gather(*tasks)
```

## 最佳实践

### 1. 测试隔离
- 每个测试使用独立的资源
- 测试结束后清理数据
- 避免测试间相互影响

### 2. 清晰的测试意图
- 使用描述性的测试名称
- 添加详细的文档字符串
- 说明测试步骤和预期结果

### 3. 合理的断言
- 验证关键业务逻辑
- 检查数据一致性
- 确认错误处理正确

### 4. 性能考虑
- 合理使用 sleep 等待
- 避免不必要的重复操作
- 并发测试控制并发数

## 测试覆盖统计

| 模块 | 测试文件 | 测试类 | 测试方法 | 状态 |
|------|---------|--------|----------|------|
| 知识库工作流 | 1 | 4 | 8 | ✅ |
| 知识库对话 | 1 | 3 | 6 | ✅ |
| 文件对话 | 1 | 1 | 2 | ✅ |
| OpenAI 对话 | 1 | 1 | 3 | ✅ |
| OpenAI API | 1 | 5 | 10 | ✅ |
| 工具调用 | 1 | 3 | 5 | ✅ |
| **总计** | **6** | **17** | **34** | ✅ |

## 持续集成

### CI/CD 配置建议

```yaml
# .github/workflows/integration-tests.yml
name: Integration Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run integration tests
        run: pytest tests/integration/ -v
```

## 故障排查

### 常见问题

1. **测试超时**
   - 增加等待时间
   - 检查服务是否正常启动
   - 验证网络连接

2. **资源清理失败**
   - 使用 try-finally 确保清理
   - 检查资源依赖关系
   - 手动清理残留数据

3. **并发测试失败**
   - 降低并发数
   - 增加超时时间
   - 检查资源限制

## 下一步计划

- [ ] 添加更多边界条件测试
- [ ] 增加性能基准测试
- [ ] 完善错误场景覆盖
- [ ] 集成到 CI/CD 流程
- [ ] 添加测试报告生成

## 参考资料

- [pytest 文档](https://docs.pytest.org/)
- [httpx 异步客户端](https://www.python-httpx.org/)
- [FastAPI 测试](https://fastapi.tiangolo.com/tutorial/testing/)
