"""Tool detection by checking multiple signals per tool."""

from pathlib import Path

from agr.tool import TOOLS


def detect_tools(repo_root: Path) -> list[str]:
    """Detect tools from their workspace paths."""
    return [
        name
        for name, tool in TOOLS.items()
        if any(
            (repo_root / signal).exists()
            for signal in tool.detection_paths or (tool.config_dir,)
        )
    ]
