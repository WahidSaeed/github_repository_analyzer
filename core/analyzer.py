import re
from collections import Counter, defaultdict
from datetime import datetime
from typing import Any


class Analyzer:

    @staticmethod
    def filter_commits(
        commits: list[dict[str, Any]], pattern: str
    ) -> list[dict[str, Any]]:
        compiled = re.compile(pattern, re.IGNORECASE)
        return [
            c for c in commits
            if compiled.search(c.get("commit", {}).get("message", ""))
        ]

    @staticmethod
    def commits_by_day(commits: list[dict[str, Any]]) -> dict[str, int]:
        counts: Counter[str] = Counter()
        for commit in commits:
            date_str = commit.get("commit", {}).get("author", {}).get("date", "")
            if date_str:
                day = date_str[:10]   # keep only YYYY-MM-DD
                counts[day] += 1
        return dict(sorted(counts.items()))

    @staticmethod
    def commits_by_weekday(commits: list[dict[str, Any]]) -> dict[str, int]:
        day_names = ["Monday", "Tuesday", "Wednesday", "Thursday",
                     "Friday", "Saturday", "Sunday"]
        counts: dict[str, int] = {d: 0 for d in day_names}
        for commit in commits:
            date_str = commit.get("commit", {}).get("author", {}).get("date", "")
            if date_str:
                try:
                    dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                    counts[day_names[dt.weekday()] ] += 1
                except ValueError:
                    continue
        return counts

    @staticmethod
    def commits_by_hour(commits: list[dict[str, Any]]) -> dict[int, int]:
        counts: dict[int, int] = {h: 0 for h in range(24)}
        for commit in commits:
            date_str = commit.get("commit", {}).get("author", {}).get("date", "")
            if date_str:
                try:
                    dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                    counts[dt.hour] += 1
                except ValueError:
                    continue
        return counts

    @staticmethod
    def commits_by_author(commits: list[dict[str, Any]]) -> dict[str, int]:
        counts: Counter[str] = Counter()
        for commit in commits:
            author = (
                commit.get("author") or {}
            ).get("login") or commit.get("commit", {}).get("author", {}).get(
                "name", "Unknown"
            )
            counts[author] += 1
        return dict(counts.most_common())

    # ── Contributor analysis ───────────────────────────────────────────────────

    @staticmethod
    def top_contributors(
        contributors: list[dict[str, Any]], limit: int = 10
    ) -> list[dict[str, Any]]:
        sorted_contributors = sorted(
            contributors,
            key=lambda c: c.get("contributions", 0),
            reverse=True,
        )
        return sorted_contributors[:limit]

    # ── Summary ────────────────────────────────────────────────────────────────

    @staticmethod
    def summary(
        repo_meta: dict[str, Any],
        commits: list[dict[str, Any]],
        contributors: list[dict[str, Any]],
    ) -> dict[str, Any]:
        by_author = Analyzer.commits_by_author(commits)
        top_author = next(iter(by_author), "N/A")

        last_date = "N/A"
        if commits:
            raw = commits[0].get("commit", {}).get("author", {}).get("date", "")
            last_date = raw[:10] if raw else "N/A"

        return {
            "name": repo_meta.get("full_name", ""),
            "description": repo_meta.get("description") or "",
            "stars": repo_meta.get("stargazers_count", 0),
            "forks": repo_meta.get("forks_count", 0),
            "open_issues": repo_meta.get("open_issues_count", 0),
            "default_branch": repo_meta.get("default_branch", "main"),
            "total_commits": len(commits),
            "total_contributors": len(contributors),
            "top_author": top_author,
            "last_commit_date": last_date,
        }
