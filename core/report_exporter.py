import csv
import json
import os
from datetime import datetime
from typing import Any

import config
from exceptions import ExportError


class ReportExporter:
    def __init__(self, reports_dir: str = config.REPORTS_DIR) -> None:
        self._dir = reports_dir
        os.makedirs(self._dir, exist_ok=True)

    def export_json(
        self,
        summary: dict[str, Any],
        commits: list[dict[str, Any]],
        contributors: list[dict[str, Any]],
        filename: str | None = None,
    ) -> str:
        filename = filename or self._timestamped_name(summary.get("name", "repo"), "json")
        path = os.path.join(self._dir, filename)

        payload = {
            "exported_at": datetime.utcnow().isoformat() + "Z",
            "summary": summary,
            "commits": self._slim_commits(commits),
            "contributors": [
                {"login": c.get("login"), "contributions": c.get("contributions")}
                for c in contributors
            ],
        }

        try:
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(payload, fh, indent=2, ensure_ascii=False)
        except OSError as exc:
            raise ExportError(f"Cannot write JSON report: {exc}") from exc

        return path

    def export_csv_commits(
        self,
        commits: list[dict[str, Any]],
        repo_name: str = "repo",
        filename: str | None = None,
    ) -> str:
        filename = filename or self._timestamped_name(f"{repo_name}_commits", "csv")
        path = os.path.join(self._dir, filename)
        slim = self._slim_commits(commits)

        try:
            with open(path, "w", newline="", encoding="utf-8") as fh:
                writer = csv.DictWriter(
                    fh,
                    fieldnames=["sha", "author", "date", "message"],
                    extrasaction="ignore",
                )
                writer.writeheader()
                writer.writerows(slim)
        except OSError as exc:
            raise ExportError(f"Cannot write CSV report: {exc}") from exc

        return path

    def export_csv_contributors(
        self,
        contributors: list[dict[str, Any]],
        repo_name: str = "repo",
        filename: str | None = None,
    ) -> str:
        filename = filename or self._timestamped_name(f"{repo_name}_contributors", "csv")
        path = os.path.join(self._dir, filename)
        sorted_contrib = sorted(
            contributors, key=lambda c: c.get("contributions", 0), reverse=True
        )

        try:
            with open(path, "w", newline="", encoding="utf-8") as fh:
                writer = csv.writer(fh)
                writer.writerow(["rank", "login", "contributions", "profile_url"])
                for rank, c in enumerate(sorted_contrib, start=1):
                    writer.writerow([
                        rank,
                        c.get("login", ""),
                        c.get("contributions", 0),
                        c.get("html_url", ""),
                    ])
        except OSError as exc:
            raise ExportError(f"Cannot write CSV report: {exc}") from exc

        return path

    def list_reports(self) -> list[str]:
        try:
            return sorted(
                f for f in os.listdir(self._dir)
                if f.endswith((".json", ".csv"))
            )
        except OSError:
            return []

    @staticmethod
    def _slim_commits(commits: list[dict[str, Any]]) -> list[dict[str, str]]:
        rows = []
        for c in commits:
            commit_data = c.get("commit", {})
            author_data = commit_data.get("author", {})
            rows.append({
                "sha": c.get("sha", "")[:7],
                "author": (
                    (c.get("author") or {}).get("login")
                    or author_data.get("name", "Unknown")
                ),
                "date": author_data.get("date", "")[:10],
                "message": commit_data.get("message", "").replace("\n", " ")[:120],
            })
        return rows

    @staticmethod
    def _timestamped_name(base: str, ext: str) -> str:
        safe_base = base.replace("/", "_").replace("\\", "_")
        ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        return f"{safe_base}_{ts}.{ext}"
