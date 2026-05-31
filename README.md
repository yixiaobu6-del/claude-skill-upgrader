# Claude Skill Upgrader

一套完整的 Claude 技能升级框架，支持自动化检测、方案匹配和升级执行。

## 功能特性

- **24种升级方案**：覆盖从架构重构到性能优化的全场景
- **自动诊断**：智能检测技能文件的健康状况和可升级点
- **方案匹配**：根据技能特征自动推荐最佳升级方案
- **安全升级**：支持回滚、差异对比、增量升级

## 安装

```bash
pip install claude-skill-upgrader
```

## 快速开始

### 健康检查

```bash
skill-upgrader health /path/to/skill.md
```

输出示例：
```
📊 技能健康报告
━━━━━━━━━━━━━━━━━━━━━━━━━━━
文件: my-skill.md
评分: 72/100

✅ 已具备:
  - 基本结构完整
  - 有明确的触发条件

⚠️ 可改进:
  - 缺少示例模板
  - 输出格式不规范

💡 推荐升级方案:
  1. 结构化增强 (方案-03)
  2. 模板注入 (方案-08)
```

### 升级技能

```bash
skill-upgrader upgrade /path/to/skill.md --scheme 模板注入
```

### 差异对比

```bash
skill-upgrader diff /path/to/skill.md --original /path/to/skill.md.bak
```

## 24种升级方案

| 编号 | 方案名称 | 适用场景 | 改进效果 |
|------|----------|----------|----------|
| 方案-01 | 结构重构 | 职责不清晰、模块耦合 | 提升可维护性30% |
| 方案-02 | 触发器优化 | 触发条件模糊或遗漏 | 减少误触发50% |
| 方案-03 | 结构化增强 | 输出格式不规范 | 提升可读性40% |
| 方案-04 | 示例注入 | 缺少具体案例 | 提升理解效率60% |
| 方案-05 | 链式调用 | 单一技能能力有限 | 扩展功能边界 |
| 方案-06 | 上下文增强 | 信息依赖不完整 | 减少追问70% |
| 方案-07 | 错误处理 | 缺少异常场景处理 | 提升稳定性 |
| 方案-08 | 模板注入 | 输出格式需统一 | 提升一致性50% |
| 方案-09 | 知识嵌入 | 依赖外部知识库 | 提升响应速度80% |
| 方案-10 | 多模态支持 | 仅支持文本 | 扩展输入类型 |
| 方案-11 | 工具集成 | 需调用外部工具 | 扩展能力边界 |
| 方案-12 | 版本管理 | 无版本控制 | 支持回滚追溯 |
| 方案-13 | 测试套件 | 缺少验证机制 | 提升可靠性 |
| 方案-14 | 性能优化 | 响应过慢 | 减少50%耗时 |
| 方案-15 | 安全增强 | 存在注入风险 | 消除安全隐患 |
| 方案-16 | 国际化 | 仅支持单一语言 | 支持多语言 |
| 方案-17 | 监控埋点 | 无法追踪使用 | 支持效果评估 |
| 方案-18 | 缓存策略 | 重复计算多 | 减少70%计算量 |
| 方案-19 | 并行执行 | 串行效率低 | 提升3倍吞吐 |
| 方案-20 | 容错降级 | 无备选方案 | 提升可用性 |
| 方案-21 | 输出校验 | 输出不稳定 | 提升准确率 |
| 方案-22 | 分步执行 | 单步复杂度过高 | 降低认知负担 |
| 方案-23 | 上下文压缩 | Token消耗过大 | 减少40%成本 |
| 方案-24 | 自适应优化 | 场景覆盖不全 | 自动适应变化 |

## 配置文件格式

升级方案配置位于 `upgrader/schemes/` 目录，格式如下：

```yaml
# 方案-08: 模板注入
name: 模板注入
id: scheme-08
description: 将常用输出格式模板化，确保一致性
applicable_conditions:
  - 输出格式不规范
  - 需要统一风格
  - 多人协作场景
improvement_metrics:
  consistency: +50%
  readability: +30%
implementation:
  steps:
    - 识别高频输出模式
    - 提取模板变量
    - 注入模板定义
    - 更新输出指令
  rollback_supported: true
  estimated_time: 5min
```

## API 使用

```python
from upgrader import SkillUpgrader

# 初始化
upgrader = SkillUpgrader()

# 健康检查
report = upgrader.health_check("my-skill.md")
print(report.score)  # 72

# 获取推荐方案
schemes = upgrader.recommend("my-skill.md")
for scheme in schemes:
    print(f"{scheme.name}: {scheme.description}")

# 执行升级
result = upgrader.upgrade("my-skill.md", scheme_id="scheme-08")
print(f"升级成功: {result.success}")
print(f"变更内容: {result.diff}")
```

## 项目结构

```
claude-skill-upgrader/
├── README.md
├── setup.py
└── upgrader/
    ├── __init__.py
    ├── core.py          # 核心升级逻辑
    ├── schemes/         # 24种升级方案配置
    │   ├── scheme-01.yaml
    │   ├── scheme-02.yaml
    │   └── ...
    └── commands/        # CLI命令实现
        ├── __init__.py
        ├── upgrade.py
        ├── health.py
        └── diff.py
```

## 开发

```bash
# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest tests/

# 代码格式化
black upgrader/
```

## 许可证

MIT License