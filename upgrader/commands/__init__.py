"""命令模块"""

from upgrader.commands.upgrade import upgrade_command
from upgrader.commands.health import health_command
from upgrader.commands.diff import diff_command

__all__ = ["upgrade_command", "health_command", "diff_command"]