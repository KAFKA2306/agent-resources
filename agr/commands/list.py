"""agr list command implementation."""

from pathlib import Path

from rich.table import Table

from agr.config import AgrConfig, find_config, find_repo_root, get_global_config_path
from agr.console import get_console
from agr.fetcher import is_skill_installed
from agr.handle import ParsedHandle, parse_handle
from agr.tool import ToolConfig


def _get_installation_status(
    handle: ParsedHandle,
    repo_root: Path | None,
    tools: list[ToolConfig],
    source: str | None,
    skills_dirs: dict[str, Path],
) -> str:
    """Summarize installation across configured tools."""
    installed_tools = [
        tool.name
        for tool in tools
        if is_skill_installed(
            handle,
            repo_root,
            tool,
            source,
            skills_dir=skills_dirs.get(tool.name),
        )
    ]

    if len(installed_tools) == len(tools):
        return "[green]installed[/green]"
    if installed_tools:
        return f"[yellow]partial ({', '.join(installed_tools)})[/yellow]"
    return "[yellow]not synced[/yellow]"


def run_list(global_install: bool = False) -> None:
    """Run the list command.

    Lists all dependencies from agr.toml with their sync status.
    """
    console = get_console()
    repo_root = None if global_install else find_repo_root()
    if not global_install and repo_root is None:
        console.print("[red]Error:[/red] Not in a git repository")
        raise SystemExit(1)

    config_path = get_global_config_path() if global_install else find_config()
    if config_path is None or (global_install and not config_path.exists()):
        name = "global agr.toml" if global_install else "agr.toml"
        command = "agr add -g <handle>" if global_install else "agr init"
        console.print(f"[yellow]No {name} found.[/yellow]")
        console.print(f"[dim]Run '{command}' to create one.[/dim]")
        return

    config = AgrConfig.load(config_path)
    tools = config.get_tools()
    skills_dirs = (
        {tool.name: tool.get_global_skills_dir() for tool in tools}
        if global_install
        else {}
    )

    if not config.dependencies:
        console.print("[yellow]No dependencies in agr.toml.[/yellow]")
        console.print("[dim]Run 'agr add <handle>' to add skills.[/dim]")
        return

    # Build table
    table = Table(show_header=True, header_style="bold")
    table.add_column("Skill", style="cyan")
    table.add_column("Type")
    table.add_column("Status")

    for dep in config.dependencies:
        identifier = dep.identifier
        local = dep.is_local
        source = "local" if local else "remote"
        source_name = None if local else dep.source or config.default_source

        try:
            if local:
                path = Path(identifier)
                handle = ParsedHandle(is_local=True, name=path.name, local_path=path)
            else:
                handle = parse_handle(identifier, prefer_local=False)
            status = _get_installation_status(
                handle, repo_root, tools, source_name, skills_dirs
            )
        except Exception:
            status = "[red]invalid[/red]"

        table.add_row(identifier, source, status)

    console.print(table)

    # Show config path
    console.print()
    console.print(f"[dim]Config: {config_path}[/dim]")
