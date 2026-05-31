"""health 命令实现"""

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from upgrader.core import SkillUpgrader, HealthScore


@click.command()
@click.argument("skill_path", type=click.Path(exists=True))
@click.option("--json", "output_json", is_flag=True, help="输出JSON格式")
@click.option("--verbose", "-v", is_flag=True, help="详细输出")
def health_command(skill_path: str, output_json: bool, verbose: bool):
    """检查技能文件健康状况

    示例:
        skill-upgrader health my-skill.md
        skill-upgrader health my-skill.md --json
        skill-upgrader health my-skill.md -v
    """
    console = Console()

    try:
        upgrader = SkillUpgrader()
        report = upgrader.health_check(skill_path)

        if output_json:
            import json
            console.print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
            return

        # 健康评分面板
        score_color = {
            HealthScore.EXCELLENT: "green",
            HealthScore.GOOD: "blue",
            HealthScore.FAIR: "yellow",
            HealthScore.POOR: "orange1",
            HealthScore.CRITICAL: "red",
        }.get(report.level, "white")

        console.print(Panel.fit(
            f"[bold {score_color}]{report.score}/100[/bold {score_color}] - {report.level.value[2]}",
            title=f"技能健康报告: {skill_path}",
        ))

        # 优势
        if report.strengths:
            console.print("\n[bold green]已具备：[/bold green]")
            for strength in report.strengths:
                console.print(f"  ✅ {strength}")

        # 问题
        if report.issues:
            console.print("\n[bold yellow]可改进：[/bold yellow]")
            for issue in report.issues:
                severity_icon = {
                    "critical": "❌",
                    "warning": "⚠️",
                    "info": "ℹ️",
                }.get(issue.severity, "•")
                console.print(f"  {severity_icon} [{issue.category}] {issue.description}")
                if verbose:
                    console.print(f"      💡 {issue.suggestion}")

        # 推荐方案
        if report.recommendations:
            console.print("\n[bold blue]推荐升级方案：[/bold blue]")
            for i, rec in enumerate(report.recommendations, 1):
                console.print(f"  {i}. {rec['name']} ({rec['id']})")
                console.print(f"     {rec['description']}")
                if verbose:
                    console.print(f"     匹配原因: {rec['match_reason']}")

    except FileNotFoundError as e:
        console.print(f"[red]错误: {e}[/red]")
        raise click.Abort()
    except Exception as e:
        console.print(f"[red]检查失败: {e}[/red]")
        raise click.Abort()