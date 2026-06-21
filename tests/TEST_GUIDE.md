# Chatchat Server 测试套件完整文档

## 测试概览

本测试套件为 Chatchat Server 提供全面的测试覆盖，包括单元测试、集成测试、安全测试和性能测试。

## 测试结构

```
tests/
├── unit/                    # 单元测试（快速、隔离）
│   ├── api/                # API 接口测试
│   │   ├── test_openai_routes.py      # OpenAI 兼容接口测试
│   │   └── test_tool_routes.py        # 工具调用接口测试
│   ├── chat/               # 对话功能测试
│   │   ├── test_kb_chat.py            # 知识库对话测试
│   │   ├── test_file_chat.py          # 文件对话测试
│   │   ├── test_agent_chat.py         # Agent 基础测试
│   │   ├── test_agent_advanced.py     # Agent 高级测试
│   │   └── test_upload_temp_docs.py   # 临时文档上传测试
│   ├── knowledge_base/     # 知识库管理测试
│   │   └── test_kb_api.py             # 知识库 CRUD 测试
│   └── security/           # 安全测试
│       ├── test_path_traversal.py     # 路径遍历防护测试
│       ├── test_input_validation.py   # 输入验证测试
│       ├── test_data_leakage.py       # 数据泄露防护测试
│       ├── test_file_security.py      # 文件安全测试
│       └── test_resource_limits.py    # 资源限制测试
├── performance/            # 性能测试（较慢）
│   ├── test_concurrent_requests.py    # 并发请求测试
│   ├── test_throughput.py             # 吞吐量测试
│   └── test_load_stress.py            # 负载压力测试
├── integration/            # 集成测试（需要真实服务）
│   └── api/
│       └── test_basic.py              # 基础集成测试
├── fixtures/               # 测试固件
├── factories/              # 测试数据工厂
├── mocks/                  # Mock 对象
└── conftest.py            # pytest 配置
```

## 测试分类说明

### 1. 单元测试 (Unit Tests)

**特点**：
- 快速执行（< 1秒/测试）
- 完全隔离，使用 Mock 对象
- 测试单个函数或类
- 不依赖外部服务

**运行方式**：
```bash
pytest tests/unit/ -v
```

### 2. 集成测试 (Integration Tests)

**特点**：
- 测试多个组件协作
- 可能使用真实服务
- 执行较慢
- 测试真实工作流

**运行方式**：
```bash
pytest tests/integration/ -v
```

### 3. 安全测试 (Security Tests)

**特点**：
- 测试安全漏洞防护
- 模拟攻击场景
- 验证输入验证和清理
- 检测数据泄露

**运行方式**：
```bash
pytest tests/unit/security/ -v
```

### 4. 性能测试 (Performance Tests)

**特点**：
- 测试并发处理能力
- 测量吞吐量和延迟
- 负载和压力测试
- 资源使用监控

**运行方式**：
```bash
pytest tests/performance/ -v
pytest tests/performance/ -v -m slow  # 只运行慢速测试
```

## 核心测试文件详解

### 知识库管理测试 (`test_kb_api.py`)

**测试内容**：知识库的创建、读取、更新、删除（CRUD）操作

**测试方法**：
- 使用 `monkeypatch` 替换数据库调用
- 使用 `MockKBService` 模拟知识库服务
- 验证输入验证和错误处理

**关键测试场景**：
1. 列出所有知识库
2. 创建知识库（含验证、重复检测）
3. 删除知识库（含权限检查）
4. 错误处理（无效名称、不存在的知识库）

### 知识库对话测试 (`test_kb_chat.py`)

**测试内容**：基于知识库的 RAG（检索增强生成）对话流程

**测试方法**：
- Mock 知识库检索服务
- Mock LLM 调用
- 测试流式和非流式响应

**关键测试场景**：
1. 检索模式（return_direct=True）
2. LLM 生成模式
3. 对话历史处理
4. 空文档处理
5. 多种知识库模式（本地、临时、搜索引擎）

### 文件对话测试 (`test_file_chat.py`)

**测试内容**：基于上传文件的问答流程

**测试方法**：
- Mock 临时向量存储
- Mock 文档检索
- 测试文件缺失处理

**关键测试场景**：
1. 文档检索
2. LLM 生成
3. 对话历史
4. 临时知识库缺失处理

### Agent 工具调用测试 (`test_agent_chat.py`, `test_agent_advanced.py`)

**测试内容**：Agent 的完整工具调用流程

**测试方法**：
- Mock Agent 执行器
- Mock 工具调用事件
- 测试工具链组合

**关键测试场景**：
1. 单工具调用
2. 多工具顺序调用
3. 工具链组合
4. 错误处理
5. 流式/非流式响应
6. MCP 支持

### OpenAI 兼容接口测试 (`test_openai_routes.py`)

**测试内容**：OpenAI API 兼容接口

**测试方法**：
- Mock OpenAI 客户端
- 测试各种 API 端点
- 验证响应格式

**关键测试场景**：
1. 模型列表
2. 对话补全（基础、流式、函数调用）
3. 嵌入向量生成
4. 图像生成
5. 文件操作（上传、列表、删除）
6. 并发控制
7. 错误处理

### 安全测试 (`test_security/`)

**测试内容**：常见安全漏洞防护

**测试方法**：
- 模拟攻击场景
- 验证输入验证
- 检查错误消息

**关键测试场景**：
1. 路径遍历攻击（`../`, `..\\`）
2. SQL 注入（`'; DROP TABLE --`）
3. 命令注入（`; rm -rf /`）
4. XSS 攻击（`<script>alert(1)</script>`）
5. 数据泄露（系统路径、API 密钥）
6. 文件上传安全
7. 资源耗尽防护

### 性能测试 (`test_performance/`)

**测试内容**：并发、吞吐量、延迟、负载测试

**测试方法**：
- 使用 `asyncio.gather` 并发执行
- 测量执行时间
- 监控资源使用

**关键测试场景**：
1. 并发请求（10-100 并发）
2. 吞吐量基准（>100 req/s）
3. 延迟测试（<10ms 平均）
4. 持续负载（3-5 秒）
5. 突发请求（100 同时）
6. 内存稳定性
7. 连接泄漏检测

## 测试工具和技术

### pytest 插件

- `pytest-asyncio`: 异步测试支持
- `pytest-cov`: 代码覆盖率
- `pytest-mock`: Mock 支持
- `pytest-benchmark`: 性能基准测试

### Mock 对象

**MockKBService**: 模拟知识库服务
```python
service = MockKBService(exists=False, create_success=True)
```

**MockLLM**: 模拟语言模型
```python
llm = MockLLM(response="Mock response")
```

**MockTool**: 模拟工具
```python
tool = MockTool("calculator", result={"answer": 42})
```

### 测试工厂

**KnowledgeBaseFactory**: 生成知识库测试数据
```python
kb_data = KnowledgeBaseFactory.build()
```

**OpenAIChatInputFactory**: 生成 OpenAI 请求数据
```python
body = OpenAIChatInputFactory.build(model="gpt-4")
```

## 运行测试

### 基本命令

```bash
# 运行所有测试
pytest

# 运行特定目录
pytest tests/unit/
pytest tests/performance/

# 运行特定文件
pytest tests/unit/knowledge_base/test_kb_api.py

# 运行特定测试
pytest tests/unit/knowledge_base/test_kb_api.py::TestCreateKnowledgeBase::test_creates_kb_successfully

# 详细输出
pytest -v

# 显示打印输出
pytest -s

# 失败时进入调试
pytest --pdb
```

### 按标记运行

```bash
# 只运行单元测试
pytest -m unit

# 只运行集成测试
pytest -m integration

# 跳过慢速测试
pytest -m "not slow"

# 只运行慢速测试
pytest -m slow
```

### 代码覆盖率

```bash
# 生成覆盖率报告
pytest --cov=chatchat --cov-report=html

# 查看覆盖率
open htmlcov/index.html

# 只显示缺失覆盖的行
pytest --cov=chatchat --cov-report=term-missing
```

### 并行执行

```bash
# 使用多个 CPU 核心
pytest -n auto

# 指定进程数
pytest -n 4
```

## 测试编写指南

### 命名规范

**文件**: `test_<module>.py`
**类**: `Test<Feature>`
**方法**: `test_<behavior>_<condition>_<expected_result>`

示例：
```python
def test_creates_kb_successfully_when_name_valid():
    pass
```

### 测试结构（AAA 模式）

```python
def test_example(self, monkeypatch):
    # Arrange - 准备测试数据和环境
    monkeypatch.setattr("module.function", mock_function)
    test_data = {"key": "value"}
    
    # Act - 执行被测试的操作
    result = function_under_test(test_data)
    
    # Assert - 验证结果
    assert result.code == 200
    assert "success" in result.msg
```

### Mock 使用

```python
# 使用 monkeypatch 替换函数
def test_with_mock(self, monkeypatch):
    def mock_function():
        return "mocked"
    
    monkeypatch.setattr("module.function", mock_function)
    result = call_function()
    assert result == "mocked"
```

### 异步测试

```python
@pytest.mark.asyncio
async def test_async_function(self):
    result = await async_function()
    assert result is not None
```

## 测试覆盖率目标

| 模块 | 目标覆盖率 | 当前状态 |
|------|-----------|---------|
| 知识库 API | >80% | ✅ |
| 对话功能 | >75% | ✅ |
| Agent 功能 | >70% | ✅ |
| OpenAI 接口 | >80% | ✅ |
| 安全功能 | >60% | ✅ |
| 整体 | >75% | 🔄 |

## 持续集成

测试在以下情况自动运行：
- 每次 Pull Request
- 每次提交到主分支
- 每日定时构建

## 故障排查

### 常见问题

**问题**: 测试超时
**解决**: 增加超时时间或检查异步操作

**问题**: Mock 不生效
**解决**: 检查 monkeypatch 路径是否正确

**问题**: 异步测试失败
**解决**: 确保使用 `@pytest.mark.asyncio` 装饰器

**问题**: 导入错误
**解决**: 检查 PYTHONPATH 或使用 `poetry run pytest`

## 贡献指南

### 添加新测试

1. 选择合适的测试目录
2. 创建或编辑测试文件
3. 遵循命名规范
4. 添加清晰的文档字符串
5. 使用适当的 Mock 对象
6. 运行测试确保通过
7. 检查代码覆盖率

### 测试审查清单

- [ ] 测试名称清晰描述测试内容
- [ ] 使用 AAA 模式组织测试
- [ ] 适当使用 Mock 对象
- [ ] 包含正常和异常情况
- [ ] 测试独立且可重复
- [ ] 添加必要的注释
- [ ] 通过所有测试
- [ ] 代码覆盖率达标

## 相关文档

- [AGENT_TESTS.md](./AGENT_TESTS.md) - Agent 测试详细文档
- [OPENAI_TESTS.md](./OPENAI_TESTS.md) - OpenAI 接口测试文档
- [SECURITY_TESTS.md](./SECURITY_TESTS.md) - 安全测试文档
- [PERFORMANCE_TESTS.md](./PERFORMANCE_TESTS.md) - 性能测试文档
- [README.md](./README.md) - 测试套件概览

## 联系方式

如有问题或建议，请：
- 提交 Issue
- 创建 Pull Request
- 联系测试团队
