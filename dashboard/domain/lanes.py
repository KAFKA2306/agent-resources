from collections.abc import Mapping
from typing import Literal, TypedDict

Lane = Literal["working", "waiting", "done", "failed"]
LANES = {"working", "waiting", "done", "failed"}


class LaneClassification(TypedDict):
    lane: Lane
    laneReason: str


_RULES: dict[tuple[str, str], tuple[Lane, str]] = {
    ("issue", "open"): ("working", "open_issue"),
    ("issue", "closed"): ("done", "closed_issue"),
    ("pull_request", "open"): ("waiting", "open_pull_request"),
    ("pull_request", "closed"): ("done", "closed_pull_request"),
    ("workflow_run", "queued"): ("working", "workflow_queued"),
    ("workflow_run", "in_progress"): ("working", "workflow_in_progress"),
    ("workflow_run", "completed"): ("done", "workflow_completed"),
    ("workflow_run", "skipped"): ("done", "workflow_skipped"),
    ("workflow_run", "failed"): ("failed", "workflow_failed"),
    ("workflow_run", "cancelled"): ("failed", "workflow_cancelled"),
}
_UNKNOWN: tuple[Lane, str] = ("waiting", "unknown_state_requires_review")


def classify_lane(item: Mapping[str, object]) -> LaneClassification:
    kind, state = item.get("kind"), item.get("state")
    key = (kind, state) if isinstance(kind, str) and isinstance(state, str) else ("", "")
    lane, reason = _RULES.get(key, _UNKNOWN)
    return {"lane": lane, "laneReason": reason}


def add_lane(item: Mapping[str, object]) -> dict[str, object]:
    return {**item, **classify_lane(item)}
