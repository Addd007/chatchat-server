# CI/CD 配置说明

## GitHub Actions 自动化测试

本项目已配置完整的 CI/CD 自动化测试流程。

### 工作流说明

#### 1. 主测试流程 (test.yml)

**触发条件**: 
- 推送到 main/master/develop 分支
- 创建 Pull Request

**测试任务**:
- **Unit Tests**: 运行所有单元测试
- **Integration Tests**: 运行集成测试
- **Security Tests**: 运行安全测试
- **Coverage**: 生成代码覆盖率报告 (要求 >80%)
- **Performance Tests**: 运行性能测试 (仅主分支)

**执行时间**: 约 15-20 分钟

#### 2. 每日测试 (nightly.yml)

**触发条件**:
- 每天凌晨 2:00 自动运行
- 可手动触发

**测试任务**:
- 运行完整测试套件
- 生成详细测试报告
- 运行性能基准测试
- 失败时自动创建 Issue

### 本地使用 Makefile

```bash
# 安装依赖
make install

# 运行所有测试
make test

# 运行单元测试
make test-unit

# 运行集成测试
make test-integration

# 运行安全测试
make test-security

# 运行性能测试
make test-performance

# 生成覆盖率报告
make coverage

# 快速测试 (跳过慢速测试)
make test-fast

# 清理测试产物
make clean

# 提交前检查
make pre-commit
```

### 查看测试结果

#### GitHub Actions 界面
1. 进入仓库的 "Actions" 标签
2. 选择对应的工作流运行
3. 查看各个任务的执行结果

#### 覆盖率报告
- 自动上传到 Codecov
- 可在 PR 中查看覆盖率变化
- HTML 报告作为 Artifact 下载

#### 测试报告
- 所有测试结果作为 Artifacts 保存
- 可下载查看详细日志

### 配置 Codecov (可选)

1. 访问 https://codecov.io
2. 使用 GitHub 账号登录
3. 添加你的仓库
4. 获取 CODECOV_TOKEN
5. 在仓库 Settings > Secrets 中添加 token

### 本地开发建议

**提交前运行**:
```bash
make pre-commit
```

**快速验证**:
```bash
make test-fast
```

**完整测试**:
```bash
make test && make coverage
```

### CI/CD 最佳实践

1. **每次提交前**: 运行 `make test-fast` 快速验证
2. **创建 PR 前**: 运行 `make test` 完整测试
3. **合并前**: 确保 CI 全部通过
4. **定期检查**: 关注每日测试报告

### 故障排查

**测试失败**:
1. 查看 GitHub Actions 日志
2. 本地复现: `make test-unit` 或 `make test-integration`
3. 检查最近的代码变更

**覆盖率下降**:
1. 查看 Codecov 报告
2. 补充缺失的测试用例
3. 运行 `make coverage` 查看详情

**性能测试失败**:
1. 检查性能基准是否合理
2. 查看资源使用情况
3. 考虑优化代码或调整阈值

### 自定义配置

修改 `.github/workflows/test.yml` 可以:
- 调整触发条件
- 添加新的测试任务
- 修改 Python 版本
- 配置通知方式

### 成本优化

GitHub Actions 免费额度:
- 公开仓库: 无限制
- 私有仓库: 2000 分钟/月

优化建议:
- 使用 `make test-fast` 跳过慢速测试
- 合理设置触发条件
- 缓存依赖加速构建

---

**配置完成后,每次代码提交都会自动运行测试,确保代码质量!**
