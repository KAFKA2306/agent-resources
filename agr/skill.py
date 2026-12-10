"""Skill validation and SKILL.md handling."""

import re
from collections.abc import Collection, Iterable, Iterator
from enum import Enum
from pathlib import Path, PurePath, PurePosixPath
from typing import TypeVar


class ResourceType(Enum):
    """Resource types supported by agr."""

    SKILL = "skill"
    # Future: INSTRUCTION = "instruction"


# Marker file for skills
SKILL_MARKER = "SKILL.md"

# Directories to exclude from skill discovery
EXCLUDED_DIRS = {
    ".git",
    "node_modules",
    "__pycache__",
    ".venv",
    "venv",
    ".tox",
    "vendor",
    "build",
    "dist",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
}


def _is_excluded_path(path: PurePath, repo_dir: PurePath) -> bool:
    """Check if a path should be excluded from skill discovery.

    Args:
        path: Path to check
        repo_dir: Root of the repository (to detect root-level SKILL.md)

    Returns:
        True if the path should be excluded
    """
    # Exclude root-level SKILL.md (parent is the repo itself)
    if path.parent == repo_dir:
        return True

    # Exclude paths containing excluded directories
    return any(part in EXCLUDED_DIRS for part in path.parts)


def _skill_dirs_on_disk(repo_dir: Path) -> Iterator[Path]:
    for marker in repo_dir.rglob(SKILL_MARKER):
        if not _is_excluded_path(marker, repo_dir):
            yield marker.parent


def is_valid_skill_dir(path: Path) -> bool:
    """Check if a directory is a valid skill (contains SKILL.md).

    Args:
        path: Path to check

    Returns:
        True if the path is a directory containing SKILL.md
    """
    if not path.is_dir():
        return False
    return (path / SKILL_MARKER).exists()


def find_skill_in_repo(repo_dir: Path, skill_name: str) -> Path | None:
    """Find a skill directory in a downloaded repo.

    Searches recursively for any directory containing SKILL.md where the
    directory name matches the skill name. Excludes common non-skill
    directories (.git, node_modules, __pycache__, etc.).

    Results are sorted by path depth (shallowest first) for deterministic
    behavior when multiple matches exist.

    Args:
        repo_dir: Path to extracted repository
        skill_name: Name of the skill to find

    Returns:
        Path to skill directory if found, None otherwise
    """
    return find_skills_in_repo(repo_dir, [skill_name]).get(skill_name)


def find_skills_in_repo(repo_dir: Path, names: Collection[str]) -> dict[str, Path]:
    return _shallowest_skill_dirs(_skill_dirs_on_disk(repo_dir), names)


def _listed_skill_dirs(paths: list[str]) -> Iterator[PurePosixPath]:
    """Return valid skill directories from a git file listing.

    Filters SKILL.md entries, excluding root-level markers and paths
    within excluded directories (.git, node_modules, etc.).

    Args:
        paths: List of file paths from git (posix-style).

    Returns:
        List of skill directory paths (parent of each valid SKILL.md).
    """
    root = PurePosixPath()
    for marker in map(PurePosixPath, paths):
        if marker.name == SKILL_MARKER and not _is_excluded_path(marker, root):
            yield marker.parent


def find_skill_in_repo_listing(
    paths: list[str], skill_name: str
) -> PurePosixPath | None:
    """Find a skill directory from a git file listing.

    Args:
        paths: List of file paths from git (posix-style).
        skill_name: Name of the skill to find.

    Returns:
        Path to skill directory (posix-style, relative), or None if not found.
    """
    return find_skills_in_repo_listing(paths, [skill_name]).get(skill_name)


def find_skills_in_repo_listing(
    paths: list[str], names: Collection[str]
) -> dict[str, PurePosixPath]:
    return _shallowest_skill_dirs(_listed_skill_dirs(paths), names)


def discover_skills_in_repo_listing(paths: list[str]) -> list[str]:
    """Discover all skill names from a git file listing.

    Returns all unique skill names found. Results are sorted alphabetically.

    Args:
        paths: List of file paths from git (posix-style).

    Returns:
        Sorted list of unique skill names found in the listing.
    """
    return sorted({d.name for d in _listed_skill_dirs(paths)})


def discover_skills_in_repo(repo_dir: Path) -> list[tuple[str, Path]]:
    """Discover all skills in a repository.

    Finds all directories containing SKILL.md anywhere in the repo,
    excluding common non-skill directories (.git, node_modules, etc.).

    When duplicate skill names exist, the shallowest path is returned.
    Results are sorted alphabetically by skill name.

    Args:
        repo_dir: Path to extracted repository

    Returns:
        List of (skill_name, skill_path) tuples, deduplicated by name
    """
    return sorted(_shallowest_skill_dirs(_skill_dirs_on_disk(repo_dir)).items())


SkillPath = TypeVar("SkillPath", bound=PurePath)


def _shallowest_skill_dirs(
    paths: Iterable[SkillPath], names: Collection[str] | None = None
) -> dict[str, SkillPath]:
    requested = dict.fromkeys(names) if names is not None else None
    selected: dict[str, SkillPath] = {}
    for path in paths:
        name = path.name
        if requested is not None and name not in requested:
            continue
        current = selected.get(name)
        if current is None or len(path.parts) < len(current.parts):
            selected[name] = path  # Preserve the first match at equal depth.
    if requested is None:
        return selected
    return {name: selected[name] for name in requested if name in selected}


def discover_all_skill_dirs(repo_dir: Path) -> list[Path]:
    """Discover all skill directories in a repository (no dedupe).

    Args:
        repo_dir: Path to repository root

    Returns:
        List of skill directories, sorted by path for determinism
    """
    return sorted(_skill_dirs_on_disk(repo_dir), key=Path.as_posix)


def get_skill_frontmatter_name(skill_dir: Path) -> str | None:
    """Extract the frontmatter name from SKILL.md if present."""
    skill_md = skill_dir / SKILL_MARKER
    if not skill_md.exists():
        return None

    content = skill_md.read_text()
    if not content.startswith("---"):
        return None

    parts = content.split("---", 2)
    if len(parts) < 3:
        return None

    frontmatter = parts[1]
    for line in frontmatter.splitlines():
        match = re.match(r"^\s*name\s*:\s*(.+)\s*$", line)
        if match:
            return match.group(1).strip()
    return None


def update_skill_md_name(skill_dir: Path, new_name: str) -> None:
    """Update the name field in SKILL.md.

    Args:
        skill_dir: Path to skill directory containing SKILL.md
        new_name: New name to set in frontmatter
    """
    skill_md = skill_dir / SKILL_MARKER
    if not skill_md.exists():
        return

    content = skill_md.read_text()

    # Check if file has YAML frontmatter
    if not content.startswith("---"):
        # No frontmatter, add it
        new_content = f"---\nname: {new_name}\n---\n\n{content}"
        skill_md.write_text(new_content)
        return

    # Split by frontmatter delimiter
    parts = content.split("---", 2)
    if len(parts) < 3:
        # Malformed frontmatter
        new_content = f"---\nname: {new_name}\n---\n\n{content}"
        skill_md.write_text(new_content)
        return

    frontmatter = parts[1]
    body = parts[2]

    # Update or add name in frontmatter
    lines = frontmatter.strip().split("\n")
    new_lines = []
    name_found = False

    for line in lines:
        if re.match(r"^\s*name\s*:", line):
            new_lines.append(f"name: {new_name}")
            name_found = True
        else:
            new_lines.append(line)

    if not name_found:
        new_lines.insert(0, f"name: {new_name}")

    new_frontmatter = "\n".join(new_lines)
    new_content = f"---\n{new_frontmatter}\n---{body}"
    skill_md.write_text(new_content)


def validate_skill_name(name: str) -> bool:
    """Validate a skill name.

    Valid names: alphanumeric, hyphens, underscores.

    Args:
        name: Skill name to validate

    Returns:
        True if valid
    """
    if not name:
        return False
    return bool(re.match(r"^[a-zA-Z0-9][a-zA-Z0-9_-]*$", name))


def create_skill_scaffold(name: str, base_dir: Path | None = None) -> Path:
    """Create a skill scaffold with SKILL.md.

    Args:
        name: Skill name
        base_dir: Directory to create skill in (defaults to cwd)

    Returns:
        Path to created skill directory

    Raises:
        ValueError: If name is invalid
        FileExistsError: If skill directory already exists
    """
    if not validate_skill_name(name):
        raise ValueError(
            f"Invalid skill name '{name}': must be alphanumeric with hyphens/underscores"
        )

    base = base_dir or Path.cwd()
    skill_dir = base / name

    if skill_dir.exists():
        raise FileExistsError(f"Directory '{name}' already exists")

    skill_dir.mkdir(parents=True)

    # Create SKILL.md with scaffold content
    skill_md = skill_dir / SKILL_MARKER
    skill_md.write_text(f"""---
name: {name}
---

# {name}

Description of what this skill does.

## When to use

Describe when Claude should use this skill.

## Instructions

Provide detailed instructions for Claude here.
""")

    return skill_dir
