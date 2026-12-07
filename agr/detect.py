"""Tool detection by checking multiple signals per tool."""

from pathlib import Path

from agr.tool import TOOLS

# Detection signals per tool: (tool_name, list of path patterns)
# Any matching path signals the tool is present.
_TOOL_SIGNALS: dict[str, list[str]] = {
    "claude": [".claude", "CLAUDE.md"],
    "cursor": [".cursor", ".cursorrules"],
    "codex": [".codex"],
    "opencode": [".opencode"],
    "copilot": [".github/copilot", ".github/skills"],
    "antigravity": [".agent"],
}


def detect_tools(repo_root: Path) -> list[str]:
    """Detect tools by checking multiple signals per tool.

    Checks for config directories, instruction files, and other
    tool-specific markers. Any single signal is enough to detect a tool.

    Args:
        repo_root: Repository root path to check.

    Returns:
        List of detected tool names. Empty list if nothing detected.
    """
    return [
        name for name in TOOLS
        if any((repo_root / signal).exists() for signal in _TOOL_SIGNALS.get(name, []))
    ]
