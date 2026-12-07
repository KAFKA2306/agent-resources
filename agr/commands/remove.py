"""agr remove command implementation."""

from pathlib import Path

from agr.config import (
    AgrConfig,
    find_config,
    find_repo_root,
    get_global_config_path,
)
from agr.console import get_console
from agr.fetcher import uninstall_skill
from agr.handle import parse_handle


def run_remove(refs: list[str], global_install: bool = False) -> None:
    """Run the remove command.

    Args:
        refs: List of handles or paths to remove
    """
    console = get_console()
    skills_dirs: dict[str, Path] | None = None
    if global_install:
        repo_root = None
        config_path = get_global_config_path()
        if not config_path.exists():
            console.print("[red]Error:[/red] No global agr.toml found")
            console.print("[dim]Run 'agr add -g <handle>' first.[/dim]")
            raise SystemExit(1)
    else:
        # Find repo root
        repo_root = find_repo_root()
        if repo_root is None:
            console.print("[red]Error:[/red] Not in a git repository")
            raise SystemExit(1)

        # Find config
        config_path = find_config()
        if config_path is None:
            console.print("[red]Error:[/red] No agr.toml found")
            raise SystemExit(1)

    config = AgrConfig.load(config_path)

    # Get configured tools
    tools = config.get_tools()
    if global_install:
        skills_dirs = {tool.name: tool.get_global_skills_dir() for tool in tools}

    # Track results
    results: list[tuple[str, bool, str]] = []

    for ref in refs:
        try:
            # Parse handle
            handle = parse_handle(ref)

            dep = config.get_by_identifier(ref)
            if dep is None:
                dep = config.get_by_identifier(handle.to_toml_handle())
            if dep is None and global_install and handle.local_path is not None:
                dep = config.get_by_identifier(str(handle.local_path.resolve()))

            source_name = None
            if dep and dep.is_remote:
                source_name = dep.source or config.default_source

            # Remove from filesystem for all configured tools
            removed_fs = False
            for tool in tools:
                target_skills_dir = (
                    skills_dirs.get(tool.name) if skills_dirs is not None else None
                )
                if uninstall_skill(
                    handle,
                    repo_root,
                    tool,
                    source_name,
                    skills_dir=target_skills_dir,
                ):
                    removed_fs = True

            removed_config = dep is not None and config.remove_dependency(dep.identifier)

            if removed_fs or removed_config:
                results.append((ref, True, "Removed"))
            else:
                results.append((ref, False, "Not found"))

        except Exception as e:
            results.append((ref, False, str(e)))

    # Save config if any changes
    successes = [r for r in results if r[1]]
    if successes:
        config.save(config_path)

    # Print results
    for ref, success, message in results:
        if success:
            console.print(f"[green]Removed:[/green] {ref}")
        elif message == "Not found":
            console.print(f"[yellow]Not found:[/yellow] {ref}")
        else:
            console.print(f"[red]Error:[/red] {ref}")
            console.print(f"  [dim]{message}[/dim]")

    # Summary
    if len(refs) > 1:
        console.print()
        console.print(
            f"[bold]Summary:[/bold] {len(successes)}/{len(refs)} skills removed"
        )
