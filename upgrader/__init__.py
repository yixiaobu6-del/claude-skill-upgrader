"""Claude Skill Upgrader - Claude技能升级框架"""

__version__ = "1.0.0"
__author__ = "Your Name"

from upgrader.core import SkillUpgrader, HealthReport, UpgradeResult, SchemeRegistry

__all__ = [
    "SkillUpgrader",
    "HealthReport",
    "UpgradeResult",
    "SchemeRegistry",
    "__version__",
]