"""upgrade 命令实现"""

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from upgrader.core import SkillUpgrader, UpgradeResult


@click.command()
@click.argument("skill_path", type=click.Path(exists=True))
@click.option("--scheme", "-s", required=True, help="升级方案ID或名称")
@click.option("--backup/--no-backup", default=True, help="是否备份原文件")
@click.option("--dry-run", is_flag=True, help="仅预览变更，不实际修改")
@click.option("--output", "-o", type=click.Path(), help="输出文件路径")
def upgrade_command(skill_path: str, scheme: str, backup: bool, dry_run: bool, output: str):
    """升级技能文件

    示例:
        skill-upgrader upgrade my-skill.md --scheme 模板注入
        skill-upgrader upgrade my-skill.md -s scheme-08 --dry-run
    """
    console = Console()

    try:
        upgrader = SkillUpgrader()

        # 匹配方案
        scheme_id = scheme
        if not scheme.startswith("scheme-"):
            # 按名称查找
            schemes = SkillUpgrader.registry.get_all_schemes()
            for sid, s in schemes.items():
                if scheme in s["name"]:
                    scheme_id = sid
                    break

        console.print(f"\n[bold blue]正在升级...[/bold blue]")
        console.print(f"  文件: {skill_path}")
        console.print(f"  方案: {scheme}")

        result = upgrader.upgrade(
            skill_path=skill_path,
            scheme_id=scheme_id,
            backup=backup,
            dry_run=dry_run,
        )

        if result.success:
            console.print(Panel.fit(
                "[bold green]升级成功！[/bold green]",
                title="结果",
            ))

            # 显示差异
            if result.diff:
                console.print("\n[bold]变更内容：[/bold]")
                console.print(result.diff)

            if dry_run:
                console.print("\n[yellow]注意: 这是预览模式，文件未被修改[/yellow]")

    except FileNotFoundError as e:
        console.print(f"[red]错误: {e}[/red]")
        raise click.Abort()
    except ValueError as e:
        console.print(f"[red]错误: {e}[/red]")
        console.print("\n可用方案:")
        table = Table(show_header=True)
        table.add_column("ID", style="cyan")
        table.add_column("名称", style="green")
        table.add_column("描述")
        for sid, s in SkillUpgrader.registry.get_all_schemes().items():
            table.add_row(sid, s["name"], s["description"])
        console.print(table)
        raise click.Abort()
    except Exception as e:
        console.print(f"[red]升级失败: {e}[/red]")
        raise click.Abort()