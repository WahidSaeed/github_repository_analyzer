import os
import subprocess
import sys
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Any

from core.report_exporter import ReportExporter
from exceptions import ExportError


class ReportsTab(ttk.Frame):

    _SUMMARY_KEYS = [
        ("name",              "Repository"),
        ("description",       "Description"),
        ("stars",             "Stars"),
        ("forks",             "Forks"),
        ("open_issues",       "Open issues"),
        ("default_branch",    "Default branch"),
        ("total_commits",     "Total commits"),
        ("total_contributors","Total contributors"),
        ("top_author",        "Top author"),
        ("last_commit_date",  "Last commit date"),
    ]

    def __init__(self, parent: ttk.Notebook) -> None:
        super().__init__(parent)
        self._summary: dict[str, Any] = {}
        self._commits: list[dict[str, Any]] = []
        self._contributors: list[dict[str, Any]] = []
        self._exporter = ReportExporter()
        self._build_ui()


    def _build_ui(self) -> None:
        summary_frame = ttk.LabelFrame(self, text="Repository summary", padding=12)
        summary_frame.pack(fill="x", padx=12, pady=(12, 6))

        self._value_vars: dict[str, tk.StringVar] = {}
        for row_idx, (key, label) in enumerate(self._SUMMARY_KEYS):
            ttk.Label(summary_frame, text=label + ":", anchor="e", width=20).grid(
                row=row_idx, column=0, sticky="e", pady=2, padx=(0, 8)
            )
            var = tk.StringVar(value="—")
            self._value_vars[key] = var
            ttk.Label(summary_frame, textvariable=var, anchor="w").grid(
                row=row_idx, column=1, sticky="w"
            )

        export_frame = ttk.LabelFrame(self, text="Export", padding=12)
        export_frame.pack(fill="x", padx=12, pady=6)

        ttk.Button(
            export_frame, text="Export JSON (full report)",
            command=self._export_json
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            export_frame, text="Export CSV — commits",
            command=self._export_csv_commits
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            export_frame, text="Export CSV — contributors",
            command=self._export_csv_contributors
        ).pack(side="left")
        ttk.Button(
            export_frame, text="Open reports folder",
            command=self._open_reports_folder
        ).pack(side="right")

        files_frame = ttk.LabelFrame(self, text="Saved reports", padding=8)
        files_frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        self._files_list = tk.Listbox(files_frame, height=8, selectmode="single")
        vsb = ttk.Scrollbar(files_frame, orient="vertical",
                            command=self._files_list.yview)
        self._files_list.configure(yscrollcommand=vsb.set)
        self._files_list.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        ttk.Button(
            files_frame, text="Refresh list", command=self._refresh_file_list
        ).pack(side="bottom", pady=(4, 0))

        self._refresh_file_list()

    def load(
        self,
        summary: dict[str, Any],
        commits: list[dict[str, Any]],
        contributors: list[dict[str, Any]],
    ) -> None:
        self._summary = summary
        self._commits = commits
        self._contributors = contributors
        self._refresh_summary_grid()
        self._refresh_file_list()

    def _refresh_summary_grid(self) -> None:
        for key, _ in self._SUMMARY_KEYS:
            value = self._summary.get(key, "—")
            self._value_vars[key].set(str(value) if value else "—")

    def _export_json(self) -> None:
        if not self._summary:
            messagebox.showinfo("No data", "Load a repository first.")
            return
        try:
            path = self._exporter.export_json(
                self._summary, self._commits, self._contributors
            )
            self._refresh_file_list()
            messagebox.showinfo("Exported", f"Report saved to:\n{path}")
        except ExportError as exc:
            messagebox.showerror("Export failed", str(exc))

    def _export_csv_commits(self) -> None:
        if not self._commits:
            messagebox.showinfo("No data", "Load a repository first.")
            return
        try:
            repo = self._summary.get("name", "repo").replace("/", "_")
            path = self._exporter.export_csv_commits(self._commits, repo_name=repo)
            self._refresh_file_list()
            messagebox.showinfo("Exported", f"Commits CSV saved to:\n{path}")
        except ExportError as exc:
            messagebox.showerror("Export failed", str(exc))

    def _export_csv_contributors(self) -> None:
        if not self._contributors:
            messagebox.showinfo("No data", "Load a repository first.")
            return
        try:
            repo = self._summary.get("name", "repo").replace("/", "_")
            path = self._exporter.export_csv_contributors(
                self._contributors, repo_name=repo
            )
            self._refresh_file_list()
            messagebox.showinfo("Exported", f"Contributors CSV saved to:\n{path}")
        except ExportError as exc:
            messagebox.showerror("Export failed", str(exc))

    def _open_reports_folder(self) -> None:
        folder = self._exporter._dir
        os.makedirs(folder, exist_ok=True)
        try:
            if sys.platform == "darwin":
                subprocess.Popen(["open", folder])
        except Exception as exc:
            messagebox.showwarning("Cannot open folder", str(exc))

    def _refresh_file_list(self) -> None:
        self._files_list.delete(0, "end")
        for fname in self._exporter.list_reports():
            self._files_list.insert("end", fname)
