from collections import Counter
from typing import Literal
from urllib.parse import urlencode

from dashboard.collectors import github_api

API_ROOT = "https://api.github.com"


RunnerFamily = Literal["self-hosted", "linux", "windows", "macos", "unknown"]
_HOSTED_LABELS: tuple[tuple[str, RunnerFamily], ...] = (
    ("ubuntu", "linux"), ("windows", "windows"), ("macos", "macos"),
)


def _runner_family(labels: list[str]) -> RunnerFamily:
    normalized = [label.lower() for label in labels]
    if "self-hosted" in normalized:
        return "self-hosted"
    for prefix, family in _HOSTED_LABELS:
        if any(label.startswith(prefix) for label in normalized):
            return family
    return "unknown"


def collect_workflow_job_usage(
    owner,
    repo,
    workflow_id,
    start,
    end,
    token,
    request_fn=github_api.request_json,
    paginate_fn=github_api.fetch_paginated,
):
    query = urlencode({"created": f"{start.isoformat()}..{end.isoformat()}", "per_page": 100})
    runs_url = f"{API_ROOT}/repos/{owner}/{repo}/actions/workflows/{workflow_id}/runs?{query}"
    runs = paginate_fn(runs_url, token=token, request_fn=request_fn, item_key="workflow_runs")

    run_ids = []
    for run in runs:
        run_id = run.get("id") if isinstance(run, dict) else None
        if not isinstance(run_id, int) or isinstance(run_id, bool) or run_id <= 0:
            raise github_api.GitHubApiError("workflow run is missing a valid id")
        run_ids.append(run_id)

    family_counts: Counter[str] = Counter()
    runner_names: Counter[str] = Counter()
    label_counts: Counter[str] = Counter()

    for run_id in run_ids:
        jobs_url = f"{API_ROOT}/repos/{owner}/{repo}/actions/runs/{run_id}/jobs?filter=latest&per_page=100"
        jobs = paginate_fn(jobs_url, token=token, request_fn=request_fn, item_key="jobs")
        for job in jobs:
            if not isinstance(job, dict):
                continue
            raw_labels = job.get("labels")
            labels = [label for label in raw_labels if isinstance(label, str) and label] if isinstance(raw_labels, list) else []
            family_counts[_runner_family(labels)] += 1
            label_counts.update(labels)
            runner_name = job.get("runner_name")
            if isinstance(runner_name, str) and runner_name:
                runner_names[runner_name] += 1

    def breakdown(counter: Counter[str]) -> list[dict[str, str | int]]:
        return [
            {"name": name, "jobs": jobs}
            for name, jobs in sorted(counter.items(), key=lambda item: (-item[1], item[0].lower()))
        ]

    return {
        "run_count": len(run_ids),
        "job_count": family_counts.total(),
        "jobs_by_runner_family": breakdown(family_counts),
        "jobs_by_runner_name": breakdown(runner_names),
        "jobs_by_runner_label": breakdown(label_counts),
        "billing_minutes_estimated": None,
        "billing_minutes_source": "not_estimated_from_jobs",
    }
