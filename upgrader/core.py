"""Claude Skill Upgrader 核心模块

提供技能诊断、方案匹配、升级执行的核心逻辑。
"""

import os
import re
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Any
import yaml


class HealthScore(Enum):
    """健康评分等级"""
    EXCELLENT = (90, 100, "优秀")
    GOOD = (70, 89, "良好")
    FAIR = (50, 69, "一般")
    POOR = (30, 49, "较差")
    CRITICAL = (0, 29, "危急")

    @classmethod
    def from_score(cls, score: int) -> "HealthScore":
        for level in cls:
            if level.value[0] <= score <= level.value[1]:
                return level
        return cls.CRITICAL


@dataclass
class HealthIssue:
    """健康检查问题"""
    severity: str  # critical, warning, info
    category: str  # 结构、内容、性能、安全
    description: str
    suggestion: str
    related_scheme: Optional[str] = None


@dataclass
class HealthReport:
    """健康检查报告"""
    file_path: str
    score: int
    level: HealthScore
    issues: List[HealthIssue] = field(default_factory=list)
    strengths: List[str] = field(default_factory=list)
    recommendations: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "file_path": self.file_path,
            "score": self.score,
            "level": self.level.value[2],
            "issues": [
                {
                    "severity": i.severity,
                    "category": i.category,
                    "description": i.description,
                    "suggestion": i.suggestion,
                    "related_scheme": i.related_scheme,
                }
                for i in self.issues
            ],
            "strengths": self.strengths,
            "recommendations": self.recommendations,
        }


@dataclass
class UpgradeResult:
    """升级结果"""
    success: bool
    scheme_id: str
    scheme_name: str
    original_content: str
    upgraded_content: str
    diff: str
    changes: List[Dict[str, Any]] = field(default_factory=list)
    error: Optional[str] = None


@dataclass
class UpgradeScheme:
    """升级方案"""
    id: str
    name: str
    description: str
    applicable_conditions: List[str]
    improvement_metrics: Dict[str, str]
    implementation: Dict[str, Any]

    @classmethod
    def from_yaml(cls, yaml_path: str) -> "UpgradeScheme":
        with open(yaml_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        return cls(
            id=data["id"],
            name=data["name"],
            description=data["description"],
            applicable_conditions=data["applicable_conditions"],
            improvement_metrics=data["improvement_metrics"],
            implementation=data["implementation"],
        )


class SchemeRegistry:
    """升级方案注册表"""

    # 24种升级方案配置
    SCHEMES = {
        "scheme-01": {
            "name": "结构重构",
            "description": "重新组织技能结构，分离职责边界",
            "applicable_conditions": ["职责不清晰", "模块耦合", "难以维护"],
            "improvement_metrics": {"可维护性": "+30%"},
        },
        "scheme-02": {
            "name": "触发器优化",
            "description": "优化触发条件，减少误触发",
            "applicable_conditions": ["触发条件模糊", "误触发频繁", "条件遗漏"],
            "improvement_metrics": {"误触发率": "-50%"},
        },
        "scheme-03": {
            "name": "结构化增强",
            "description": "添加结构化输出格式定义",
            "applicable_conditions": ["输出格式不规范", "缺少结构", "难以解析"],
            "improvement_metrics": {"可读性": "+40%"},
        },
        "scheme-04": {
            "name": "示例注入",
            "description": "添加具体案例和示例",
            "applicable_conditions": ["缺少案例", "理解困难", "抽象程度高"],
            "improvement_metrics": {"理解效率": "+60%"},
        },
        "scheme-05": {
            "name": "链式调用",
            "description": "设计技能间的调用链路",
            "applicable_conditions": ["单一技能能力有限", "需要组合能力", "场景复杂"],
            "improvement_metrics": {"功能覆盖": "扩展"},
        },
        "scheme-06": {
            "name": "上下文增强",
            "description": "完善上下文依赖声明",
            "applicable_conditions": ["信息依赖不完整", "追问频繁", "缺少前置条件"],
            "improvement_metrics": {"追问率": "-70%"},
        },
        "scheme-07": {
            "name": "错误处理",
            "description": "添加异常场景处理逻辑",
            "applicable_conditions": ["缺少异常处理", "边界条件未覆盖", "错误信息不清晰"],
            "improvement_metrics": {"稳定性": "提升"},
        },
        "scheme-08": {
            "name": "模板注入",
            "description": "将常用输出格式模板化",
            "applicable_conditions": ["输出格式需统一", "多人协作", "风格不一致"],
            "improvement_metrics": {"一致性": "+50%"},
        },
        "scheme-09": {
            "name": "知识嵌入",
            "description": "嵌入必要的领域知识",
            "applicable_conditions": ["依赖外部知识库", "响应延迟", "知识获取成本高"],
            "improvement_metrics": {"响应速度": "+80%"},
        },
        "scheme-10": {
            "name": "多模态支持",
            "description": "扩展支持图像、音频等输入",
            "applicable_conditions": ["仅支持文本", "需要视觉理解", "多模态场景"],
            "improvement_metrics": {"输入类型": "扩展"},
        },
        "scheme-11": {
            "name": "工具集成",
            "description": "集成外部工具调用能力",
            "applicable_conditions": ["需调用外部工具", "能力边界受限", "需要外部资源"],
            "improvement_metrics": {"能力边界": "扩展"},
        },
        "scheme-12": {
            "name": "版本管理",
            "description": "添加版本控制支持",
            "applicable_conditions": ["无版本控制", "回滚困难", "变更追溯缺失"],
            "improvement_metrics": {"可追溯性": "提升"},
        },
        "scheme-13": {
            "name": "测试套件",
            "description": "添加自动化测试用例",
            "applicable_conditions": ["缺少验证机制", "质量不稳定", "回归测试困难"],
            "improvement_metrics": {"可靠性": "提升"},
        },
        "scheme-14": {
            "name": "性能优化",
            "description": "优化响应性能",
            "applicable_conditions": ["响应过慢", "资源消耗大", "并发能力弱"],
            "improvement_metrics": {"耗时": "-50%"},
        },
        "scheme-15": {
            "name": "安全增强",
            "description": "消除安全隐患",
            "applicable_conditions": ["存在注入风险", "权限控制缺失", "数据泄露风险"],
            "improvement_metrics": {"安全性": "提升"},
        },
        "scheme-16": {
            "name": "国际化",
            "description": "添加多语言支持",
            "applicable_conditions": ["仅支持单一语言", "需要国际化", "多地区部署"],
            "improvement_metrics": {"语言覆盖": "扩展"},
        },
        "scheme-17": {
            "name": "监控埋点",
            "description": "添加使用追踪和效果评估",
            "applicable_conditions": ["无法追踪使用", "效果评估困难", "缺少反馈机制"],
            "improvement_metrics": {"可观测性": "提升"},
        },
        "scheme-18": {
            "name": "缓存策略",
            "description": "添加智能缓存机制",
            "applicable_conditions": ["重复计算多", "资源消耗大", "响应慢"],
            "improvement_metrics": {"计算量": "-70%"},
        },
        "scheme-19": {
            "name": "并行执行",
            "description": "改造为并行执行模式",
            "applicable_conditions": ["串行效率低", "独立任务多", "耗时聚合"],
            "improvement_metrics": {"吞吐量": "+200%"},
        },
        "scheme-20": {
            "name": "容错降级",
            "description": "添加备选方案和降级策略",
            "applicable_conditions": ["无备选方案", "单点故障", "可用性要求高"],
            "improvement_metrics": {"可用性": "提升"},
        },
        "scheme-21": {
            "name": "输出校验",
            "description": "添加输出质量校验机制",
            "applicable_conditions": ["输出不稳定", "质量波动", "缺少验证"],
            "improvement_metrics": {"准确率": "提升"},
        },
        "scheme-22": {
            "name": "分步执行",
            "description": "拆分复杂任务为分步执行",
            "applicable_conditions": ["单步复杂度过高", "认知负担重", "错误率高"],
            "improvement_metrics": {"认知负担": "降低"},
        },
        "scheme-23": {
            "name": "上下文压缩",
            "description": "优化Token使用效率",
            "applicable_conditions": ["Token消耗过大", "成本高", "上下文冗余"],
            "improvement_metrics": {"成本": "-40%"},
        },
        "scheme-24": {
            "name": "自适应优化",
            "description": "添加自适应调整机制",
            "applicable_conditions": ["场景覆盖不全", "固定逻辑", "需要动态调整"],
            "improvement_metrics": {"适应性": "提升"},
        },
    }

    @classmethod
    def get_scheme(cls, scheme_id: str) -> Optional[Dict[str, Any]]:
        return cls.SCHEMES.get(scheme_id)

    @classmethod
    def get_all_schemes(cls) -> Dict[str, Dict[str, Any]]:
        return cls.SCHEMES.copy()

    @classmethod
    def find_applicable_schemes(cls, issues: List[str]) -> List[Dict[str, Any]]:
        """根据问题列表查找适用的升级方案"""
        applicable = []
        for scheme_id, scheme in cls.SCHEMES.items():
            for condition in scheme["applicable_conditions"]:
                for issue in issues:
                    if condition in issue or issue in condition:
                        applicable.append({
                            "id": scheme_id,
                            **scheme,
                            "match_reason": condition,
                        })
                        break
        return applicable


class SkillAnalyzer:
    """技能分析器"""

    def __init__(self):
        self.structure_patterns = {
            "has_trigger": r"(TRIGGER|触发|触发条件|trigger)",
            "has_context": r"(CONTEXT|上下文|背景|context)",
            "has_instructions": r"(INSTRUCTIONS|指令|步骤|instructions)",
            "has_output": r"(OUTPUT|输出|结果|output)",
            "has_examples": r"(EXAMPLES|示例|例子|example)",
        }

    def analyze(self, content: str) -> Dict[str, Any]:
        """分析技能文件内容"""
        analysis = {
            "structure": self._analyze_structure(content),
            "content": self._analyze_content(content),
            "metrics": self._calculate_metrics(content),
        }
        return analysis

    def _analyze_structure(self, content: str) -> Dict[str, bool]:
        """分析结构完整性"""
        structure = {}
        for key, pattern in self.structure_patterns.items():
            structure[key] = bool(re.search(pattern, content, re.IGNORECASE))
        return structure

    def _analyze_content(self, content: str) -> Dict[str, Any]:
        """分析内容特征"""
        lines = content.split("\n")
        return {
            "total_lines": len(lines),
            "non_empty_lines": len([l for l in lines if l.strip()]),
            "code_blocks": len(re.findall(r"```", content)),
            "has_templates": "template" in content.lower() or "模板" in content,
            "has_conditions": "if" in content.lower() or "当" in content,
        }

    def _calculate_metrics(self, content: str) -> Dict[str, int]:
        """计算各项指标"""
        return {
            "length": len(content),
            "complexity": content.count("\n\n") + content.count("- ") + content.count("* "),
        }


class SkillUpgrader:
    """技能升级器主类"""

    def __init__(self, schemes_dir: Optional[str] = None):
        self.registry = SchemeRegistry()
        self.analyzer = SkillAnalyzer()
        self.schemes_dir = schemes_dir

    def health_check(self, skill_path: str) -> HealthReport:
        """执行健康检查"""
        path = Path(skill_path)
        if not path.exists():
            raise FileNotFoundError(f"技能文件不存在: {skill_path}")

        content = path.read_text(encoding="utf-8")
        analysis = self.analyzer.analyze(content)

        issues = []
        strengths = []

        # 检查结构完整性
        structure = analysis["structure"]
        if not structure["has_trigger"]:
            issues.append(HealthIssue(
                severity="critical",
                category="结构",
                description="缺少触发条件定义",
                suggestion="添加TRIGGER部分明确触发条件",
                related_scheme="scheme-02",
            ))
        else:
            strengths.append("有明确的触发条件")

        if not structure["has_instructions"]:
            issues.append(HealthIssue(
                severity="warning",
                category="结构",
                description="缺少执行指令部分",
                suggestion="添加INSTRUCTIONS部分说明执行步骤",
                related_scheme="scheme-03",
            ))
        else:
            strengths.append("有明确的执行指令")

        if not structure["has_output"]:
            issues.append(HealthIssue(
                severity="warning",
                category="结构",
                description="缺少输出格式定义",
                suggestion="添加OUTPUT部分定义输出格式",
                related_scheme="scheme-08",
            ))

        if not structure["has_examples"]:
            issues.append(HealthIssue(
                severity="info",
                category="内容",
                description="缺少示例部分",
                suggestion="添加EXAMPLES部分提供具体案例",
                related_scheme="scheme-04",
            ))

        # 计算分数
        base_score = 100
        for issue in issues:
            if issue.severity == "critical":
                base_score -= 20
            elif issue.severity == "warning":
                base_score -= 10
            else:
                base_score -= 5

        score = max(0, base_score)
        level = HealthScore.from_score(score)

        # 获取推荐方案
        applicable_schemes = self.registry.find_applicable_schemes(
            [i.description for i in issues]
        )

        return HealthReport(
            file_path=str(path),
            score=score,
            level=level,
            issues=issues,
            strengths=strengths,
            recommendations=applicable_schemes[:3],
        )

    def upgrade(
        self,
        skill_path: str,
        scheme_id: str,
        backup: bool = True,
        dry_run: bool = False,
    ) -> UpgradeResult:
        """执行技能升级"""
        path = Path(skill_path)
        if not path.exists():
            raise FileNotFoundError(f"技能文件不存在: {skill_path}")

        scheme = self.registry.get_scheme(scheme_id)
        if not scheme:
            raise ValueError(f"未知方案: {scheme_id}")

        original_content = path.read_text(encoding="utf-8")

        # 根据方案执行升级
        upgraded_content = self._apply_scheme(original_content, scheme)

        # 生成差异
        diff = self._generate_diff(original_content, upgraded_content)

        if backup:
            backup_path = path.with_suffix(path.suffix + ".bak")
            backup_path.write_text(original_content, encoding="utf-8")

        if not dry_run:
            path.write_text(upgraded_content, encoding="utf-8")

        return UpgradeResult(
            success=True,
            scheme_id=scheme_id,
            scheme_name=scheme["name"],
            original_content=original_content,
            upgraded_content=upgraded_content,
            diff=diff,
        )

    def _apply_scheme(self, content: str, scheme: Dict[str, Any]) -> str:
        """应用升级方案"""
        scheme_id = list(self.registry.SCHEMES.keys())[
            list(self.registry.SCHEMES.values()).index(scheme)
        ]

        # 根据方案类型应用不同的转换
        if scheme_id == "scheme-03":  # 结构化增强
            return self._enhance_structure(content)
        elif scheme_id == "scheme-04":  # 示例注入
            return self._inject_examples(content)
        elif scheme_id == "scheme-08":  # 模板注入
            return self._inject_template(content)
        elif scheme_id == "scheme-06":  # 上下文增强
            return self._enhance_context(content)
        else:
            # 默认：添加方案注释
            header = f"<!-- 升级说明: {scheme['name']} - {scheme['description']} -->\n"
            return header + content

    def _enhance_structure(self, content: str) -> str:
        """结构化增强"""
        if "## 输出格式" not in content and "## OUTPUT" not in content:
            output_section = """

## 输出格式

请按以下结构输出：

```
### 标题
[输出标题]

### 内容
[主要内容]

### 备注
[补充说明]
```
"""
            content += output_section
        return content

    def _inject_examples(self, content: str) -> str:
        """示例注入"""
        if "## 示例" not in content and "## EXAMPLES" not in content:
            examples_section = """

## 示例

### 示例 1
**输入：** 示例输入内容
**输出：** 示例输出内容

### 示例 2
**输入：** 另一个示例输入
**输出：** 另一个示例输出
"""
            content += examples_section
        return content

    def _inject_template(self, content: str) -> str:
        """模板注入"""
        if "## 输出模板" not in content:
            template_section = """

## 输出模板

```template
# 模板名称
## 标题
{{title}}

## 正文
{{content}}

## 标签
{{tags}}
```
"""
            content += template_section
        return content

    def _enhance_context(self, content: str) -> str:
        """上下文增强"""
        if "## 上下文依赖" not in content and "## CONTEXT" not in content.upper():
            context_section = """

## 上下文依赖

本技能依赖以下上下文信息：

1. **必需上下文**
   - 用户当前工作目录
   - 项目类型识别

2. **可选上下文**
   - 用户偏好设置
   - 历史交互记录
"""
            content += context_section
        return content

    def _generate_diff(self, original: str, upgraded: str) -> str:
        """生成差异对比"""
        import difflib

        diff = difflib.unified_diff(
            original.splitlines(keepends=True),
            upgraded.splitlines(keepends=True),
            fromfile="原始版本",
            tofile="升级版本",
        )
        return "".join(diff)

    def diff(self, file1: str, file2: str) -> str:
        """对比两个文件的差异"""
        path1, path2 = Path(file1), Path(file2)

        if not path1.exists():
            raise FileNotFoundError(f"文件不存在: {file1}")
        if not path2.exists():
            raise FileNotFoundError(f"文件不存在: {file2}")

        content1 = path1.read_text(encoding="utf-8")
        content2 = path2.read_text(encoding="utf-8")

        return self._generate_diff(content1, content2)