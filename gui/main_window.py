import threading
import tkinter as tk
from tkinter import messagebox, ttk

import config
from api.github_client import GitHubClient
from core.analyzer import Analyzer
from exceptions import AppError
from gui.commits_tab import CommitsTab
from gui.contributors_tab import ContributorsTab
from gui.reports_tab import ReportsTab


class MainWindow(tk.Tk):

    def __init__(self) -> None:
        super().__init__()
        self.title(config.APP_TITLE)
        self.geometry(config.WINDOW_SIZE)
        self.minsize(900, 600)
        ttk.Style(self).theme_use(config.THEME)

        self._client = GitHubClient()
        self._repo_meta: dict = {}
        self._commits: list = []
        self._contributors: list = []
        self._branches: list[str] = []

        self._build_ui()

    def _build_ui(self) -> None:
        top = ttk.Frame(self, padding=(12, 8))
        top.pack(fill="x", side="top")

        ttk.Label(top, text="Repository:").pack(side="left")

        self._repo_var = tk.StringVar(value="owner/repo")
        repo_entry = ttk.Entry(top, textvariable=self._repo_var, width=30)
        repo_entry.pack(side="left", padx=(6, 0))
        repo_entry.bind("<Return>", lambda _: self._on_search())

        ttk.Label(top, text="Branch:").pack(side="left", padx=(12, 0))
        self._branch_var = tk.StringVar(value="main")
        self._branch_combo = ttk.Combobox(
            top, textvariable=self._branch_var, width=14, state="readonly"
        )
        self._branch_combo.pack(side="left", padx=(4, 0))
        self._branch_combo.bind("<<ComboboxSelected>>", lambda _: self._reload_commits())

        self._search_btn = ttk.Button(top, text="Analyse", command=self._on_search)
        self._search_btn.pack(side="left", padx=(10, 0))

        self._clear_cache_btn = ttk.Button(
            top, text="Clear cache", command=self._on_clear_cache
        )
        self._clear_cache_btn.pack(side="left", padx=(6, 0))

        self._rate_label = ttk.Label(top, text="", foreground="gray")
        self._rate_label.pack(side="right", padx=8)

        self._progress = ttk.Progressbar(self, mode="indeterminate")
        self._progress.pack(fill="x", side="top")

        self._notebook = ttk.Notebook(self)
        self._notebook.pack(fill="both", expand=True, padx=8, pady=(4, 0))

        self._commits_tab = CommitsTab(self._notebook)
        self._contributors_tab = ContributorsTab(self._notebook)
        self._reports_tab = ReportsTab(self._notebook)

        self._notebook.add(self._commits_tab, text=" Commits ")
        self._notebook.add(self._contributors_tab, text=" Contributors ")
        self._notebook.add(self._reports_tab, text=" Reports ")

        self._status_var = tk.StringVar(value="Enter a repository and click Analyse.")
        status_bar = ttk.Label(
            self, textvariable=self._status_var,
            relief="sunken", anchor="w", padding=(8, 2)
        )
        status_bar.pack(fill="x", side="bottom")

    def _on_search(self) -> None:
        raw = self._repo_var.get().strip()
        parts = raw.split("/")
        if len(parts) != 2 or not all(parts):
            messagebox.showwarning(
                "Invalid input",
                "Please enter the repository as  owner/repo  (e.g. torvalds/linux).",
            )
            return
        self._owner, self._repo = parts
        self._fetch_all()

    def _on_clear_cache(self) -> None:
        from core.cache_manager import CacheManager
        n = CacheManager().clear_all()
        self._set_status(f"Cache cleared — {n} file(s) removed.")

    def _reload_commits(self) -> None:
        if not hasattr(self, "_owner"):
            return
        branch = self._branch_var.get()
        self._set_status(f"Fetching commits for branch '{branch}'…")
        self._set_loading(True)
        threading.Thread(
            target=self._fetch_commits_thread,
            args=(self._owner, self._repo, branch),
            daemon=True,
        ).start()

    def _fetch_all(self) -> None:
        self._set_loading(True)
        self._set_status(f"Fetching data for {self._owner}/{self._repo}…")
        threading.Thread(target=self._fetch_all_thread, daemon=True).start()

    def _fetch_all_thread(self) -> None:
        try:
            repo_meta = self._client.get_repo(self._owner, self._repo)
            branches = self._client.get_branches(self._owner, self._repo)
            branch_names = [b["name"] for b in branches]
            default = repo_meta.get("default_branch", "main")
            branch = default if default in branch_names else (branch_names[0] if branch_names else "main")

            commits = self._client.get_commits(self._owner, self._repo, branch=branch)
            contributors = self._client.get_contributors(self._owner, self._repo)

            self.after(0, self._on_data_ready, repo_meta, branch_names, branch, commits, contributors)
        except AppError as exc:
            self.after(0, self._on_fetch_error, str(exc))

    def _fetch_commits_thread(self, owner: str, repo: str, branch: str) -> None:
        try:
            commits = self._client.get_commits(owner, repo, branch=branch)
            self.after(0, self._on_commits_ready, commits)
        except AppError as exc:
            self.after(0, self._on_fetch_error, str(exc))

    def _on_data_ready(
        self,
        repo_meta: dict,
        branch_names: list[str],
        branch: str,
        commits: list,
        contributors: list,
    ) -> None:
        self._repo_meta = repo_meta
        self._commits = commits
        self._contributors = contributors

        self._branch_combo["values"] = branch_names
        self._branch_var.set(branch)

        summary = Analyzer.summary(repo_meta, commits, contributors)
        self._commits_tab.load(commits, summary)
        self._contributors_tab.load(contributors, summary)
        self._reports_tab.load(summary, commits, contributors)

        self._refresh_rate_label()
        self._set_loading(False)
        self._set_status(
            f"Loaded {len(commits)} commits · {len(contributors)} contributors"
            f" — {repo_meta.get('full_name', '')}"
        )

    def _on_commits_ready(self, commits: list) -> None:
        self._commits = commits
        summary = Analyzer.summary(self._repo_meta, commits, self._contributors)
        self._commits_tab.load(commits, summary)
        self._set_loading(False)
        self._set_status(f"Loaded {len(commits)} commits for branch '{self._branch_var.get()}'")

    def _on_fetch_error(self, message: str) -> None:
        self._set_loading(False)
        self._set_status(f"Error: {message}")
        messagebox.showerror("Fetch error", message)


    def _set_loading(self, loading: bool) -> None:
        if loading:
            self._progress.start(10)
            self._search_btn.state(["disabled"])
        else:
            self._progress.stop()
            self._search_btn.state(["!disabled"])

    def _set_status(self, text: str) -> None:
        self._status_var.set(text)

    def _refresh_rate_label(self) -> None:
        try:
            rl = self._client.check_rate_limit()
            remaining = rl.get("remaining", "?")
            limit = rl.get("limit", "?")
            self._rate_label.config(text=f"API: {remaining}/{limit} requests left")
        except AppError:
            pass
