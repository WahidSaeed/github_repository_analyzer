import tkinter as tk
from tkinter import ttk
from typing import Any

from core.analyzer import Analyzer
from core.visualizer import Visualizer


class ContributorsTab(ttk.Frame):
    
    def __init__(self, parent: ttk.Notebook) -> None:
        super().__init__(parent)
        self._contributors: list[dict[str, Any]] = []
        self._build_ui()

    def _build_ui(self) -> None:
        self._summary_frame = ttk.Frame(self, padding=(12, 6))
        self._summary_frame.pack(fill="x")
        self._summary_labels: dict[str, ttk.Label] = {}
        for key in ("total_contributors", "top_author", "total_commits"):
            lbl = ttk.Label(self._summary_frame, text="—", foreground="gray")
            lbl.pack(side="left", padx=16)
            self._summary_labels[key] = lbl

        ttk.Separator(self, orient="horizontal").pack(fill="x")

        paned = ttk.PanedWindow(self, orient="horizontal")
        paned.pack(fill="both", expand=True, padx=8, pady=8)

        left = ttk.Frame(paned)
        paned.add(left, weight=2)

        cols = ("rank", "login", "contributions", "profile")
        self._tree = ttk.Treeview(left, columns=cols, show="headings")
        self._tree.heading("rank", text="#")
        self._tree.heading("login", text="Username")
        self._tree.heading("contributions", text="Commits")
        self._tree.heading("profile", text="Profile URL")
        self._tree.column("rank", width=40, anchor="center", stretch=False)
        self._tree.column("login", width=130, stretch=False)
        self._tree.column("contributions", width=80, anchor="center", stretch=False)
        self._tree.column("profile", width=220)

        vsb = ttk.Scrollbar(left, orient="vertical", command=self._tree.yview)
        self._tree.configure(yscrollcommand=vsb.set)
        self._tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        right = ttk.Frame(paned)
        paned.add(right, weight=3)

        chart_nb = ttk.Notebook(right)
        chart_nb.pack(fill="both", expand=True)

        self._chart_bar = ttk.Frame(chart_nb)
        self._chart_pie = ttk.Frame(chart_nb)
        chart_nb.add(self._chart_bar, text=" Bar chart ")
        chart_nb.add(self._chart_pie, text=" Pie chart ")

    def load(self, contributors: list[dict[str, Any]], summary: dict[str, Any]) -> None:
        self._contributors = contributors
        self._refresh_summary(summary)
        self._refresh_tree()
        self._refresh_charts()


    def _refresh_summary(self, summary: dict[str, Any]) -> None:
        self._summary_labels["total_contributors"].config(
            text=f"Contributors: {summary.get('total_contributors', '—')}"
        )
        self._summary_labels["top_author"].config(
            text=f"Top author: {summary.get('top_author', '—')}"
        )
        self._summary_labels["total_commits"].config(
            text=f"Total commits: {summary.get('total_commits', '—')}"
        )

    def _refresh_tree(self) -> None:
        self._tree.delete(*self._tree.get_children())
        ranked = Analyzer.top_contributors(self._contributors, limit=len(self._contributors))
        for rank, c in enumerate(ranked, start=1):
            self._tree.insert("", "end", values=(
                rank,
                c.get("login", ""),
                c.get("contributions", 0),
                c.get("html_url", ""),
            ))

    def _refresh_charts(self) -> None:
        Visualizer.clear_frame(self._chart_bar)
        Visualizer.clear_frame(self._chart_pie)

        canvas = Visualizer.top_contributors_bar(self._chart_bar, self._contributors)
        canvas.get_tk_widget().pack(fill="both", expand=True)

        canvas2 = Visualizer.contributor_share_pie(self._chart_pie, self._contributors)
        canvas2.get_tk_widget().pack(fill="both", expand=True)
