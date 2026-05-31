"""CLI入口模块 - 提供命令行接口"""

import click
from rich.console import Console
from rich.table import Table


console = Console()


@click.group()
def cli():
    """Claude Skill Upgrader - Claude技能自动诊断与升级工具"""
    pass


@cli.command()
def version():
    """显示版本信息"""
    from upgrader import __version__
    console.print(f"Claude Skill Upgrader v{__version__}")


@cli.command()
@click.argument("skill_path", type=click.Path(exists=True))
def health(skill_path):
    """检查技能文件健康状态"""
    from upgrader.core import SkillUpgrader

    upgrader = SkillUpgrader()
    report = upgrader.health_check(skill_path)

    console.print(f"\n[bold]健康检查报告[/bold]")
    console.print(f"  文件: {report.file_path}")
    console.print(f"  评分: {report.score}/100")
    console.print(f"  等级: {report.level.value[2]}")

    if report.issues:
        console.print("\n[bold red]发现问题:[/bold red]")
        for issue in report.issues:
            console.print(f"  [{issue.severity}] {issue.description}")

    if report.strengths:
        console.print("\n[bold green]优势:[/bold green]")
        for strength in report.strengths:
            console.print(f"  ✓ {strength}")


@cli.command()
@click.argument("skill_path", type=click.Path(exists=True))
@click.option("--scheme", "-s", required=True, help="升级方案ID或名称")
@click.option("--backup/--no-backup", default=True, help="是否备份原文件")
@click.option("--dry-run", is_flag=True, help="仅预览变更，不实际修改")
def upgrade(skill_path, scheme, backup, dry_run):
    """升级技能文件"""
    from upgrader.commands.upgrade import upgrade_command
    upgrade_command(skill_path, scheme, backup, dry_run, None)


@cli.command()
@click.argument("file1", type=click.Path(exists=True))
@click.argument("file2", type=click.Path(exists=True))
def diff(file1, file2):
    """对比两个技能文件的差异"""
    from upgrader.core import SkillUpgrader

    upgrader = SkillUpgrader()
    result = upgrader.diff(file1, file2)
    console.print(result)


@cli.command()
def list_schemes():
    """列出所有可用的升级方案"""
    from upgrader.core import SkillUpgrader

    upgrader = SkillUpgrader()
    table = Table(title="可用升级方案")
    table.add_column("ID", style="cyan")
    table.add_column("名称", style="green")
    table.add_column("描述")

    for sid, scheme in upgrader.registry.get_all_schemes().items():
        table.add_row(sid, scheme["name"], scheme["description"])

    console.print(table)


def main():
    """主入口函数"""
    cli()


if __name__ == "__main__":
    main()
