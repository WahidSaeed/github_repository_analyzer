import re
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Any

from core.analyzer import Analyzer
from core.visualizer import Visualizer
import config


class CommitsTab(ttk.Frame):
    def __init__(self, parent: ttk.Notebook) -> None:
        super().__init__(parent)
        self._commits: list[dict[str, Any]] = []
        self._filtered: list[dict[str, Any]] = []
        self._build_ui()

    def _build_ui(self) -> None:
        filter_bar = ttk.Frame(self, padding=(8, 6))
        filter_bar.pack(fill="x")

        ttk.Label(filter_bar, text="Filter commits (regex):").pack(side="left")
        self._filter_var = tk.StringVar(value=config.DEFAULT_COMMIT_FILTER)
        filter_entry = ttk.Entry(filter_bar, textvariable=self._filter_var, width=35)
        filter_entry.pack(side="left", padx=(6, 0))
        filter_entry.bind("<Return>", lambda _: self._apply_filter())

        ttk.Button(filter_bar, text="Apply", command=self._apply_filter).pack(
            side="left", padx=(6, 0)
        )
        ttk.Button(filter_bar, text="Reset", command=self._reset_filter).pack(
            side="left", padx=(4, 0)
        )

        self._count_label = ttk.Label(filter_bar, text="", foreground="gray")
        self._count_label.pack(side="right", padx=8)

        paned = ttk.PanedWindow(self, orient="horizontal")
        paned.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        left = ttk.Frame(paned)
        paned.add(left, weight=2)

        cols = ("sha", "author", "date", "message")
        self._tree = ttk.Treeview(left, columns=cols, show="headings", selectmode="browse")
        self._tree.heading("sha", text="SHA")
        self._tree.heading("author", text="Author")
        self._tree.heading("date", text="Date")
        self._tree.heading("message", text="Message")
        self._tree.column("sha", width=70, stretch=False)
        self._tree.column("author", width=120, stretch=False)
        self._tree.column("date", width=90, stretch=False)
        self._tree.column("message", width=340)

        vsb = ttk.Scrollbar(left, orient="vertical", command=self._tree.yview)
        self._tree.configure(yscrollcommand=vsb.set)
        self._tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        right = ttk.Frame(paned)
        paned.add(right, weight=3)

        chart_nb = ttk.Notebook(right)
        chart_nb.pack(fill="both", expand=True)

        self._chart_timeline = ttk.Frame(chart_nb)
        self._chart_weekday  = ttk.Frame(chart_nb)
        self._chart_hour     = ttk.Frame(chart_nb)

        chart_nb.add(self._chart_timeline, text=" Timeline ")
        chart_nb.add(self._chart_weekday,  text=" By weekday ")
        chart_nb.add(self._chart_hour,     text=" By hour ")


    def load(self, commits: list[dict[str, Any]], summary: dict[str, Any]) -> None:
        self._commits = commits
        self._filtered = commits
        self._filter_var.set(config.DEFAULT_COMMIT_FILTER)
        self._refresh_tree()
        self._refresh_charts()

    def _apply_filter(self) -> None:
        pattern = self._filter_var.get().strip()
        try:
            self._filtered = Analyzer.filter_commits(self._commits, pattern)
        except re.error as exc:
            messagebox.showerror("Invalid regex", f"The pattern is not valid:\n{exc}")
            return
        self._refresh_tree()
        self._refresh_charts()

    def _reset_filter(self) -> None:
        self._filter_var.set(config.DEFAULT_COMMIT_FILTER)
        self._filtered = self._commits
        self._refresh_tree()
        self._refresh_charts()

    def _refresh_tree(self) -> None:
        self._tree.delete(*self._tree.get_children())
        for c in self._filtered:
            commit_data = c.get("commit", {})
            author = (
                (c.get("author") or {}).get("login")
                or commit_data.get("author", {}).get("name", "Unknown")
            )
            date = commit_data.get("author", {}).get("date", "")[:10]
            sha = c.get("sha", "")[:7]
            msg = commit_data.get("message", "").split("\n")[0][:80]
            self._tree.insert("", "end", values=(sha, author, date, msg))

        total = len(self._commits)
        shown = len(self._filtered)
        self._count_label.config(
            text=f"Showing {shown} / {total} commits"
        )

    def _refresh_charts(self) -> None:
        Visualizer.clear_frame(self._chart_timeline)
        Visualizer.clear_frame(self._chart_weekday)
        Visualizer.clear_frame(self._chart_hour)

        day_data = Analyzer.commits_by_day(self._filtered)
        canvas = Visualizer.commits_over_time(self._chart_timeline, day_data)
        canvas.get_tk_widget().pack(fill="both", expand=True)

        wd_data = Analyzer.commits_by_weekday(self._filtered)
        canvas2 = Visualizer.commits_by_weekday(self._chart_weekday, wd_data)
        canvas2.get_tk_widget().pack(fill="both", expand=True)

        hr_data = Analyzer.commits_by_hour(self._filtered)
        canvas3 = Visualizer.commits_by_hour(self._chart_hour, hr_data)
        canvas3.get_tk_widget().pack(fill="both", expand=True)
