import argparse
import json
import os
from functools import partial
from pathlib import Path
from urllib.parse import quote

from dashboard.collectors.github_api import (
    DEFAULT_CONCURRENCY,
    GitHubApiError,
    atomic_write_json,
    map_public_repositories,
    request_json,
)


def normalize_workflow_run(raw, repository):
    if repository.get("visibility") != "public":
        return None
    run_id = raw.get("id")
    run_number = raw.get("run_number")
    workflow_name = raw.get("name")
    status = raw.get("status")
    conclusion = raw.get("conclusion")
    url = raw.get("html_url")
    created_at = raw.get("created_at")
    updated_at = raw.get("updated_at")
    if not isinstance(run_id, int) or run_id < 1:
        raise ValueError("workflow run id is missing")
    if not isinstance(run_number, int) or run_number < 1:
        raise ValueError("workflow run number is missing")
    if not workflow_name or not status or not url or not created_at or not updated_at:
        raise ValueError("workflow run payload is incomplete")
    return {
        "id": f"{repository['id']}:workflow_run:{run_id}",
        "repositoryId": repository["id"],
        "runNumber": run_number,
        "workflowName": workflow_name,
        "status": status,
        "conclusion": conclusion,
        "url": url,
        "createdAt": created_at,
        "updatedAt": updated_at,
    }


def _collect_repository_workflow_run(repository, token, request_fn):
    owner = quote(repository["owner"], safe="")
    name = quote(repository["name"], safe="")
    url = f"https://api.github.com/repos/{owner}/{name}/actions/runs?per_page=1"
    payload, _headers = request_fn(url, token)
    raw_runs = payload.get("workflow_runs") if isinstance(payload, dict) else None
    if not isinstance(raw_runs, list):
        raise GitHubApiError("unexpected workflow runs response shape")
    if not raw_runs:
        return None
    return normalize_workflow_run(raw_runs[0], repository)


def collect_latest_workflow_runs(
    repositories,
    token=None,
    request_fn=request_json,
    concurrency=DEFAULT_CONCURRENCY,
):
    results = map_public_repositories(
        repositories,
        partial(_collect_repository_workflow_run, token=token, request_fn=request_fn),
        concurrency=concurrency,
        thread_name_prefix="workflow-fetch",
    )
    return sorted((run for run in results if run is not None), key=lambda run: run["repositoryId"])


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--repositories", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--concurrency", type=int, default=DEFAULT_CONCURRENCY)
    args = parser.parse_args(argv)
    repositories = json.loads(Path(args.repositories).read_text(encoding="utf-8"))
    runs = collect_latest_workflow_runs(
        repositories,
        token=os.getenv("GITHUB_TOKEN"),
        concurrency=args.concurrency,
    )
    atomic_write_json(args.output, runs)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
