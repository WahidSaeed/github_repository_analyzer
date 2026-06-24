import urllib.parse
import urllib.request
import json
from typing import Any

import config
from exceptions import APIError, AuthenticationError, RateLimitError, RepoNotFoundError
from core.cache_manager import CacheManager


class GitHubClient:
    def __init__(self) -> None:
        self._cache = CacheManager()
        self._headers: dict[str, str] = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if config.GITHUB_TOKEN:
            self._headers["Authorization"] = f"Bearer {config.GITHUB_TOKEN}"

    # ── Public interface ───────────────────────────────────────────────────────

    def get_repo(self, owner: str, repo: str) -> dict[str, Any]:
        cache_key = f"repo_{owner}_{repo}"
        cached = self._cache.get(cache_key)
        if cached is not None:
            return cached

        url = f"{config.GITHUB_API_BASE}/repos/{owner}/{repo}"
        data = self._get(url)
        self._cache.set(cache_key, data)
        return data

    def get_commits(
        self,
        owner: str,
        repo: str,
        branch: str = "main",
        since: str | None = None,
        until: str | None = None,
    ) -> list[dict[str, Any]]:
        cache_key = f"commits_{owner}_{repo}_{branch}_{since}_{until}"
        cached = self._cache.get(cache_key)
        if cached is not None:
            return cached

        params: dict[str, str] = {"sha": branch, "per_page": "100"}
        if since:
            params["since"] = since
        if until:
            params["until"] = until

        url = f"{config.GITHUB_API_BASE}/repos/{owner}/{repo}/commits"
        data = self._get_paginated(url, params)
        self._cache.set(cache_key, data)
        return data

    def get_contributors(self, owner: str, repo: str) -> list[dict[str, Any]]:
        cache_key = f"contributors_{owner}_{repo}"
        cached = self._cache.get(cache_key)
        if cached is not None:
            return cached

        url = f"{config.GITHUB_API_BASE}/repos/{owner}/{repo}/contributors"
        data = self._get_paginated(url, {"per_page": "100", "anon": "false"})
        self._cache.set(cache_key, data)
        return data

    def get_branches(self, owner: str, repo: str) -> list[dict[str, Any]]:
        cache_key = f"branches_{owner}_{repo}"
        cached = self._cache.get(cache_key)
        if cached is not None:
            return cached

        url = f"{config.GITHUB_API_BASE}/repos/{owner}/{repo}/branches"
        data = self._get_paginated(url, {"per_page": "100"})
        self._cache.set(cache_key, data)
        return data

    def check_rate_limit(self) -> dict[str, Any]:
        url = f"{config.GITHUB_API_BASE}/rate_limit"
        response = self._get(url)
        return response.get("rate", {})

    # ── Private helpers ────────────────────────────────────────────────────────

    def _get(self, url: str, params: dict[str, str] | None = None) -> dict[str, Any]:
        full_url = self._build_url(url, params or {})
        req = urllib.request.Request(full_url, headers=self._headers)
        try:
            with urllib.request.urlopen(req, timeout=config.REQUEST_TIMEOUT) as resp:
                return json.loads(resp.read().decode())
        except urllib.error.HTTPError as exc:
            self._raise_for_status(exc)
        except urllib.error.URLError as exc:
            raise APIError(f"Network error: {exc.reason}") from exc

    def _get_paginated(
        self, url: str, params: dict[str, str]
    ) -> list[dict[str, Any]]:
        results: list[dict[str, Any]] = []
        page = 1
        while page <= config.MAX_PAGES:
            paged_params = {**params, "page": str(page)}
            full_url = self._build_url(url, paged_params)
            req = urllib.request.Request(full_url, headers=self._headers)
            try:
                with urllib.request.urlopen(
                    req, timeout=config.REQUEST_TIMEOUT
                ) as resp:
                    chunk: list[dict[str, Any]] = json.loads(resp.read().decode())
            except urllib.error.HTTPError as exc:
                self._raise_for_status(exc)
            except urllib.error.URLError as exc:
                raise APIError(f"Network error: {exc.reason}") from exc

            if not chunk:
                break
            results.extend(chunk)
            page += 1

        return results

    @staticmethod
    def _build_url(base: str, params: dict[str, str]) -> str:
        if not params:
            return base
        return f"{base}?{urllib.parse.urlencode(params)}"

    @staticmethod
    def _raise_for_status(exc: urllib.error.HTTPError) -> None:
        body = exc.read().decode(errors="replace")
        try:
            detail = json.loads(body).get("message", body)
        except json.JSONDecodeError:
            detail = body

        if exc.code == 401:
            raise AuthenticationError()
        if exc.code == 403:
            # Check if it's a rate-limit response
            reset = exc.headers.get("X-RateLimit-Reset")
            raise RateLimitError(int(reset) if reset else None)
        if exc.code == 404:
            raise RepoNotFoundError(detail)
        raise APIError(f"GitHub API error {exc.code}: {detail}", status_code=exc.code)
