"""diff 命令实现"""

import click
from rich.console import Console
from rich.panel import Panel

from upgrader.core import SkillUpgrader


@click.command()
@click.argument("file1", type=click.Path(exists=True))
@click.argument("file2", type=click.Path(exists=True))
@click.option("--side-by-side", is_flag=True, help="并排显示差异")
def diff_command(file1: str, file2: str, side_by_side: bool):
    """对比两个技能文件的差异

    示例:
        skill-upgrader diff original.md upgraded.md
        skill-upgrader diff skill.md skill.md.bak
    """
    console = Console()

    try:
        upgrader = SkillUpgrader()
        diff_output = upgrader.diff(file1, file2)

        if not diff_output.strip():
            console.print("[green]两个文件内容相同，无差异[/green]")
            return

        console.print(Panel.fit(
            f"[bold]对比: {file1} vs {file2}[/bold]",
            title="文件差异",
        ))

        console.print(diff_output)

        # 统计变更
        added = diff_output.count("+") - 1  # 减去文件头
        removed = diff_output.count("-") - 1

        console.print(f"\n[green]+{added} 行添加[/green]  [red]-{removed} 行删除[/red]")

    except FileNotFoundError as e:
        console.print(f"[red]错误: {e}[/red]")
        raise click.Abort()
    except Exception as e:
        console.print(f"[red]对比失败: {e}[/red]")
        raise click.Abort()