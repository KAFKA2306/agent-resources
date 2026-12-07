import json
import os
import tempfile
import time
from collections.abc import Callable, Iterable, Mapping
from concurrent.futures import ThreadPoolExecutor
from http.client import RemoteDisconnected
from pathlib import Path
from typing import TypeVar
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener, urlopen

DEFAULT_CONCURRENCY = 6
MAX_CONCURRENCY = 8
API_VERSION = "2026-03-10"
TRANSIENT_ATTEMPTS = 3
TRANSIENT_RETRY_DELAYS = (0.5, 1.5)
TRANSIENT_HTTP_STATUSES = frozenset({502})
_REPOSITORY_DETAIL_FIELDS = {
    "private",
    "visibility",
    "archived",
    "description",
    "topics",
    "default_branch",
}
_REPOSITORY_PAYLOAD_CACHE = {}


_Result = TypeVar("_Result")


def map_public_repositories(
    repositories: Iterable[Mapping[str, object]],
    collect: Callable[[Mapping[str, object]], _Result],
    *,
    concurrency: int,
    thread_name_prefix: str,
) -> list[_Result]:
    if not isinstance(concurrency, int) or isinstance(concurrency, bool) or not 1 <= concurrency <= MAX_CONCURRENCY:
        raise ValueError(f"concurrency must be an integer from 1 to {MAX_CONCURRENCY}")
    public = [repository for repository in repositories if repository.get("visibility") == "public"]
    if not public:
        return []
    with ThreadPoolExecutor(max_workers=min(concurrency, len(public)), thread_name_prefix=thread_name_prefix) as executor:
        return list(executor.map(collect, public))


class GitHubApiError(RuntimeError):
    def __init__(self, message, *, status=None, headers=None, response_body=None):
        super().__init__(message)
        self.status = status
        self.headers = headers or {}
        self.response_body = response_body or ""


def _cache_repository_payloads(items):
    for item in items:
        if not isinstance(item, dict):
            continue
        api_url = item.get("url")
        if (
            not isinstance(api_url, str)
            or not api_url.startswith("https://api.github.com/repos/")
            or not _REPOSITORY_DETAIL_FIELDS.issubset(item)
        ):
            continue
        _REPOSITORY_PAYLOAD_CACHE[api_url] = item


def request_json(url, token=None):
    cached = _REPOSITORY_PAYLOAD_CACHE.get(url)
    if cached is not None:
        return dict(cached), {}

    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": API_VERSION,
        "User-Agent": "KAFKA2306-agent-resources-dashboard",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = Request(url, headers=headers)
    last_transport_error = None
    last_http_error = None
    for attempt in range(TRANSIENT_ATTEMPTS):
        try:
            with urlopen(request, timeout=30) as response:
                payload = json.loads(response.read().decode("utf-8"))
                return payload, dict(response.headers.items())
        except HTTPError as exc:
            try:
                body = exc.read().decode("utf-8", errors="replace")
            except Exception:
                body = ""
            response_headers = dict(exc.headers.items()) if exc.headers else {}
            if exc.code in TRANSIENT_HTTP_STATUSES:
                last_http_error = GitHubApiError(
                    f"GitHub API request failed with HTTP {exc.code}: {url}",
                    status=exc.code,
                    headers=response_headers,
                    response_body=body,
                )
                if attempt + 1 >= TRANSIENT_ATTEMPTS:
                    raise last_http_error from exc
                time.sleep(TRANSIENT_RETRY_DELAYS[attempt])
                continue
            raise GitHubApiError(
                f"GitHub API request failed with HTTP {exc.code}: {url}",
                status=exc.code,
                headers=response_headers,
                response_body=body,
            ) from exc
        except json.JSONDecodeError as exc:
            raise GitHubApiError(f"GitHub API returned invalid JSON: {url}") from exc
        except (URLError, TimeoutError, RemoteDisconnected, ConnectionResetError) as exc:
            last_transport_error = exc
            if attempt + 1 >= TRANSIENT_ATTEMPTS:
                break
            time.sleep(TRANSIENT_RETRY_DELAYS[attempt])
    raise GitHubApiError(
        f"GitHub API request failed after {TRANSIENT_ATTEMPTS} transport attempts: {url}"
    ) from last_transport_error


class _NoRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def request_text(url, token=None):
    """Fetch GitHub text evidence without forwarding auth to signed redirects."""
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": API_VERSION,
        "User-Agent": "KAFKA2306-agent-resources-factory",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = Request(url, headers=headers)
    opener = build_opener(_NoRedirectHandler())
    last_transport_error = None
    for attempt in range(TRANSIENT_ATTEMPTS):
        try:
            with opener.open(request, timeout=30) as response:
                return response.read().decode("utf-8", errors="replace"), dict(response.headers.items())
        except HTTPError as exc:
            if exc.code in {301, 302, 303, 307, 308}:
                location = exc.headers.get("Location") if exc.headers else None
                if not isinstance(location, str) or not location.startswith("https://"):
                    raise GitHubApiError(
                        f"GitHub text redirect is invalid: {url}",
                        status=exc.code,
                    ) from exc
                redirected = Request(
                    location,
                    headers={"User-Agent": "KAFKA2306-agent-resources-factory"},
                )
                try:
                    with urlopen(redirected, timeout=30) as response:
                        return (
                            response.read().decode("utf-8", errors="replace"),
                            dict(response.headers.items()),
                        )
                except (URLError, TimeoutError, RemoteDisconnected, ConnectionResetError) as redirect_exc:
                    last_transport_error = redirect_exc
                    if attempt + 1 >= TRANSIENT_ATTEMPTS:
                        break
                    time.sleep(TRANSIENT_RETRY_DELAYS[attempt])
                    continue
            try:
                body = exc.read().decode("utf-8", errors="replace")
            except Exception:
                body = ""
            response_headers = dict(exc.headers.items()) if exc.headers else {}
            raise GitHubApiError(
                f"GitHub text request failed with HTTP {exc.code}: {url}",
                status=exc.code,
                headers=response_headers,
                response_body=body,
            ) from exc
        except (URLError, TimeoutError, RemoteDisconnected, ConnectionResetError) as exc:
            last_transport_error = exc
            if attempt + 1 >= TRANSIENT_ATTEMPTS:
                break
            time.sleep(TRANSIENT_RETRY_DELAYS[attempt])
    raise GitHubApiError(
        f"GitHub text request failed after {TRANSIENT_ATTEMPTS} transport attempts: {url}"
    ) from last_transport_error


def request_mutation(url, token=None, *, method="POST", payload=None):
    if method not in {"POST", "PUT", "PATCH", "DELETE"}:
        raise ValueError("mutation method must be POST, PUT, PATCH, or DELETE")

    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": API_VERSION,
        "User-Agent": "KAFKA2306-agent-resources-factory",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")

    request = Request(url, headers=headers, data=data, method=method)
    try:
        with urlopen(request, timeout=30) as response:
            body = response.read()
            if not body:
                return {}, dict(response.headers.items())
            try:
                return json.loads(body.decode("utf-8")), dict(response.headers.items())
            except json.JSONDecodeError as exc:
                raise GitHubApiError(f"GitHub API mutation returned invalid JSON: {url}") from exc
    except HTTPError as exc:
        try:
            body = exc.read().decode("utf-8", errors="replace")
        except Exception:
            body = ""
        response_headers = dict(exc.headers.items()) if exc.headers else {}
        raise GitHubApiError(
            f"GitHub API mutation failed with HTTP {exc.code}: {url}",
            status=exc.code,
            headers=response_headers,
            response_body=body,
        ) from exc
    except (URLError, TimeoutError, RemoteDisconnected, ConnectionResetError) as exc:
        # Mutations are deliberately not retried here. A transport error can occur
        # after GitHub accepted the write, so replaying it would violate bounded,
        # idempotent factory behavior.
        raise GitHubApiError(f"GitHub API mutation transport failed: {url}") from exc


def next_link(headers):
    link = headers.get("Link") or headers.get("link")
    if not link:
        return None
    for part in link.split(","):
        section = part.strip()
        if 'rel="next"' not in section:
            continue
        start = section.find("<")
        end = section.find(">", start + 1)
        if start >= 0 and end > start:
            return section[start + 1 : end]
    return None


def fetch_paginated(url, token=None, request_fn=request_json, item_key=None):
    items = []
    seen = set()
    current = url
    while current:
        if current in seen:
            raise GitHubApiError("pagination cycle detected")
        seen.add(current)
        payload, headers = request_fn(current, token)
        page_items = payload.get(item_key) if item_key else payload
        if not isinstance(page_items, list):
            raise GitHubApiError("unexpected GitHub API response shape")
        _cache_repository_payloads(page_items)
        items.extend(page_items)
        current = next_link(headers)
    return items


def atomic_write_json(path, payload):
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary_name = tempfile.mkstemp(
        prefix=f".{destination.name}.", suffix=".tmp", dir=destination.parent
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        os.replace(temporary_name, destination)
    except Exception:
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass
        raise
