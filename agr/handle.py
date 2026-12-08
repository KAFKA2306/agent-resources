"""Handle parsing for agr.

Handle formats:
- Remote: "username/skill" or "username/repo/skill"
- Local: "./path/to/skill" or "path/to/skill"

Installed naming (Windows-compatible using -- separator) used on collisions:
- Remote: "username--skill" or "username--repo--skill"
- Local: "local--skillname"

For tools with nested directory support (e.g., Cursor):
- Remote: username/repo/skill/ or username/skill/
- Local: local/skillname/
"""

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from agr.exceptions import InvalidHandleError

if TYPE_CHECKING:
    from agr.tool import ToolConfig

# Separator used in installed directory names (Windows-compatible)
INSTALLED_NAME_SEPARATOR = "--"
# Prefix for local skills in installed name
LOCAL_PREFIX = "local"
# Legacy separator (colon) for backward compatibility during migration
LEGACY_SEPARATOR = ":"
DEFAULT_REPO_NAME = "skills"
LEGACY_DEFAULT_REPO_NAME = "agent-resources"


def iter_repo_candidates(repo: str | None) -> list[tuple[str, bool]]:
    """Return repo candidates for owner-only handles.

    Args:
        repo: Explicit repo name or None for defaults.

    Returns:
        List of (repo_name, is_legacy) candidates in priority order.
    """
    if repo:
        return [(repo, False)]
    return [
        (DEFAULT_REPO_NAME, False),
        (LEGACY_DEFAULT_REPO_NAME, True),
    ]


@dataclass
class ParsedHandle:
    """Parsed resource handle."""

    username: str | None = None  # GitHub username, None for local
    repo: str | None = None  # Repository name, None = default (skills)
    name: str = ""  # Skill name (final segment)
    is_local: bool = False  # True for local path references
    local_path: Path | None = None  # Original local path if is_local

    @property
    def is_remote(self) -> bool:
        """True if this is a remote GitHub reference."""
        return not self.is_local and self.username is not None

    def to_toml_handle(self) -> str:
        """Convert to agr.toml format.

        Examples:
            Remote: "kasperjunge/commit" or "maragudk/skills/collaboration"
            Local: "./my-skill"
        """
        if self.is_local and self.local_path:
            return str(self.local_path)

        if not self.username:
            return self.name

        if self.repo:
            return f"{self.username}/{self.repo}/{self.name}"
        return f"{self.username}/{self.name}"

    def to_installed_name(self) -> str:
        """Convert to installed directory name.

        Uses INSTALLED_NAME_SEPARATOR (--) for Windows compatibility.

        Examples:
            Remote: "kasperjunge--commit" or "maragudk--skills--collaboration"
            Local: "local--my-skill"
        """
        sep = INSTALLED_NAME_SEPARATOR
        if self.is_local:
            return f"{LOCAL_PREFIX}{sep}{self.name}"

        if not self.username:
            return self.name

        if self.repo:
            return f"{self.username}{sep}{self.repo}{sep}{self.name}"
        return f"{self.username}{sep}{self.name}"

    def get_github_repo(self) -> tuple[str, str]:
        """Get (owner, repo_name) for git download.

        Returns:
            Tuple of (owner, repo_name). repo_name defaults to "skills".

        Raises:
            InvalidHandleError: If this is a local handle.
        """
        if self.is_local:
            raise InvalidHandleError("Cannot get GitHub repo for local handle")
        if not self.username:
            raise InvalidHandleError("No username in handle")
        return (self.username, self.repo or DEFAULT_REPO_NAME)

    def to_skill_path(self, tool: "ToolConfig") -> Path:
        """Get default skill installation path based on tool capabilities.

        Args:
            tool: Tool configuration determining path structure

        Returns:
            Path relative to the skills directory.
            - Flat tools (Claude): Path("<skill-name>") by default
            - Nested tools (Cursor): Path("local/my-skill") or Path("user/repo/skill")
        """
        if tool.supports_nested:
            if self.is_local:
                return Path("local") / self.name
            if self.repo:
                return Path(self.username or "") / self.repo / self.name
            return Path(self.username or "") / self.name
        return Path(self.name)

    def get_skill_name_for_tool(self, tool: "ToolConfig") -> str:
        """Get the default SKILL.md name field value for a tool.

        Args:
            tool: Tool configuration determining naming convention

        Returns:
            Name to use in SKILL.md frontmatter by default.
            - Flat tools (Claude): Skill name (e.g., "bluesky")
            - Nested tools (Cursor): Skill name (e.g., "bluesky")
        """
        return self.name


def parse_handle(ref: str, *, prefer_local: bool = True) -> ParsedHandle:
    """Parse a handle string into components.

    Args:
        ref: Handle string. Examples:
            - "kasperjunge/commit" -> remote, user=kasperjunge, name=commit
            - "maragudk/skills/collaboration" -> remote, user=maragudk, repo=skills, name=collaboration
            - "./my-skill" -> local, name=my-skill
            - "../other/skill" -> local, name=skill
        prefer_local: Prefer local paths when the ref exists on disk.

    Returns:
        ParsedHandle with parsed components.

    Raises:
        InvalidHandleError: If the handle format is invalid.
    """
    if not ref or not ref.strip():
        raise InvalidHandleError("Empty handle")

    ref = ref.strip()

    if prefer_local:
        path = Path(ref)
        if ref.startswith(("./", "../", "/")) or path.exists():
            _validate_no_separator_in_name(ref, path.name)
            return ParsedHandle(is_local=True, name=path.name, local_path=path)

    parts = ref.split("/")
    if len(parts) == 1:
        raise InvalidHandleError(
            f"Invalid handle '{ref}': remote handles require username/name format"
        )
    if len(parts) > 3:
        raise InvalidHandleError(
            f"Invalid handle '{ref}': too many path segments (expected user/name or user/repo/name)"
        )

    username, *middle, skill_name = parts
    repo = middle[0] if middle else None
    _validate_no_separator_in_components(
        ref, username=username, repo=repo, skill_name=skill_name
    )
    return ParsedHandle(username=username, repo=repo, name=skill_name)


def _validate_no_separator_in_name(ref: str, name: str) -> None:
    """Validate that a name doesn't contain the reserved separator sequence.

    Args:
        ref: Original handle string for error messages.
        name: The name to validate.

    Raises:
        InvalidHandleError: If the name contains the separator.
    """
    if INSTALLED_NAME_SEPARATOR in name:
        raise InvalidHandleError(
            f"Invalid handle '{ref}': name '{name}' contains reserved sequence '{INSTALLED_NAME_SEPARATOR}'"
        )


def _validate_no_separator_in_components(
    ref: str,
    *,
    username: str | None = None,
    repo: str | None = None,
    skill_name: str | None = None,
) -> None:
    """Validate that no component contains the reserved separator sequence.

    Args:
        ref: Original handle string for error messages.
        username: GitHub username to validate.
        repo: Repository name to validate.
        skill_name: Skill name to validate.

    Raises:
        InvalidHandleError: If any component contains the separator.
    """
    sep = INSTALLED_NAME_SEPARATOR
    for component, name in [
        ("username", username),
        ("repo", repo),
        ("skill name", skill_name),
    ]:
        if name and sep in name:
            raise InvalidHandleError(
                f"Invalid handle '{ref}': {component} '{name}' contains reserved sequence '{sep}'"
            )


def installed_name_to_toml_handle(installed_name: str) -> str:
    """Convert installed directory name back to agr.toml handle.

    Supports both new separator format and legacy colon format for backward compatibility.

    Args:
        installed_name: Directory name like "kasperjunge--commit" or "local--my-skill"
                       (also accepts legacy "kasperjunge:commit" or "local:my-skill")

    Returns:
        Handle like "kasperjunge/commit" or the local path
    """
    separator = (
        LEGACY_SEPARATOR
        if LEGACY_SEPARATOR in installed_name
        else INSTALLED_NAME_SEPARATOR
    )
    parts = installed_name.split(separator)
    if len(parts) > 1 and parts[0] == LOCAL_PREFIX:
        return parts[1]
    return "/".join(parts)
