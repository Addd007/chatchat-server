# Agent 工具调用完整流程测试

## 概述

本文档描述了 Agent 工具调用完整流程的测试覆盖情况。

## 测试文件

### 1. `tests/unit/chat/test_agent_chat.py` - Agent 基础测试

包含 Agent 核心功能的单元测试：

#### TestAgentChatBasic - 基础功能测试
- **test_agent_chat_with_single_tool_call**: 测试单个工具调用流程
  - 验证工具调用请求的生成
  - 验证工具执行结果的处理
  - 验证最终响应的生成

#### TestAgentChatMultiTurn - 多轮对话测试
- **test_agent_chat_with_multiple_tool_calls**: 测试多个工具顺序调用
  - 验证多个工具的链式调用
  - 验证工具间的数据传递
  - 验证最终结果的整合

#### TestAgentChatErrorHandling - 错误处理测试
- **test_agent_handles_tool_error**: 测试工具执行错误的处理
  - 验证工具错误的捕获
  - 验证错误信息的传递
  - 验证 Agent 的错误恢复机制

### 2. `tests/unit/chat/test_agent_advanced.py` - Agent 高级测试

包含 Agent 高级功能的测试：

#### TestAgentChatNonStreaming - 非流式响应测试
- **test_returns_complete_response**: 测试非流式模式下的完整响应
  - 验证非流式响应的格式
  - 验证工具调用信息的聚合
  - 验证完整响应的结构

#### TestAgentChatToolChaining - 工具链测试
- **test_chains_multiple_tools**: 测试工具链组合
  - 验证搜索 → 读取 → 知识库查询的完整链路
  - 验证工具间的依赖关系
  - 验证结果的组合逻辑

#### TestAgentChatMCP - MCP 支持测试
- **test_enables_mcp_when_requested**: 测试 MCP 连接启用
  - 验证 MCP 配置的加载
  - 验证 MCP 工具的调用
  - 验证 MCP 连接的管理

## 测试覆盖的场景

### ✅ 已完成
1. **单工具调用流程**
   - 工具请求生成
   - 工具执行
   - 结果返回

2. **多工具调用流程**
   - 顺序调用多个工具
   - 工具间数据传递
   - 结果整合

3. **错误处理**
   - 工具执行失败
   - 错误信息传递
   - 错误恢复

4. **流式与非流式响应**
   - 流式输出
   - 非流式完整响应

5. **工具链组合**
   - 搜索 + 读取 + 知识库
   - 复杂工具链

6. **MCP 支持**
   - MCP 连接启用
   - MCP 工具调用

### 🔄 待补充（可选）
1. **对话历史处理**
   - 历史消息的传递
   - 上下文的维护

2. **自定义模型配置**
   - 不同模型的使用
   - 参数配置

3. **并发工具调用**
   - 多个工具并行执行
   - 结果同步

4. **工具超时处理**
   - 超时检测
   - 超时恢复

## 运行测试

### 运行所有 Agent 测试

```bash
# 使用虚拟环境
.venv/bin/python -m pytest tests/unit/chat/test_agent_chat.py -v
.venv/bin/python -m pytest tests/unit/chat/test_agent_advanced.py -v

# 或使用 poetry
poetry run pytest tests/unit/chat/test_agent_chat.py -v
poetry run pytest tests/unit/chat/test_agent_advanced.py -v
```

### 运行特定测试

```bash
# 测试单工具调用
.venv/bin/python -m pytest tests/unit/chat/test_agent_chat.py::TestAgentChatBasic::test_agent_chat_with_single_tool_call -v

# 测试多工具调用
.venv/bin/python -m pytest tests/unit/chat/test_agent_chat.py::TestAgentChatMultiTurn::test_agent_chat_with_multiple_tool_calls -v

# 测试工具链
.venv/bin/python -m pytest tests/unit/chat/test_agent_advanced.py::TestAgentChatToolChaining::test_chains_multiple_tools -v
```

## Mock 对象说明

### MockAgentExecutor
模拟 Agent 执行器，用于控制工具调用流程。

### MockPlatformToolsActionToolStart
模拟工具调用开始事件，包含工具名称和输入参数。

### MockPlatformToolsActionToolEnd
模拟工具调用结束事件，包含工具输出结果。

### MockPlatformToolsFinish
模拟 Agent 完成事件，包含最终响应。

### MockPlatformToolsLLMStatus
模拟 LLM 思考状态，用于流式输出中间状态。

## 测试策略

1. **隔离性**: 所有测试使用 mock 对象，不依赖真实的 LLM 或工具
2. **完整性**: 覆盖从请求到响应的完整流程
3. **可维护性**: 使用清晰的测试结构和命名
4. **可扩展性**: 易于添加新的测试场景

## 下一步

按照简历优先级，接下来应该完善：
1. ✅ Agent 工具调用完整流程（已完成）
2. ⚠️ OpenAI 兼容接口（部分完成，需补充流式响应和函数调用）
3. ❌ 安全测试（未开始）
4. ❌ 并发性能测试（未开始）
5. ❌ 覆盖率报告和测试文档（未开始）
