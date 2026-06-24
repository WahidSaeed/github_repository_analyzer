# GitHub Repository Analyzer

A Python/Tkinter desktop application that analyses any public GitHub repository —
commit history, contributor activity, and visualised trends.

Built for M602 Computer Programming · Gisma University of Applied Sciences.

---

## Features

| Feature | Detail |
|---|---|
| Commit history | Paginated fetch, displayed in a sortable table |
| Regex filter | Filter commits by message using any Python regex |
| Charts | Timeline, weekday distribution, hour-of-day heatmap |
| Contributor stats | Ranked leaderboard, bar chart, pie chart |
| Branch switching | Switch branches without re-searching |
| Disk cache | JSON cache with 1-hour TTL — avoids redundant API calls |
| Export | Full JSON report or CSV (commits / contributors) |
| Rate-limit display | Live remaining API requests shown in the toolbar |

---

## Setup

### 1 — Clone and install dependencies
```bash
git clone https://github.com/YOUR_USERNAME/github-analyzer.git
cd github-analyzer
pip install -r requirements.txt
```

### 2 — Create a GitHub Personal Access Token
1. Go to https://github.com/settings/tokens
2. Generate a new token (classic) — only `public_repo` read scope is needed
3. Copy the token

### 3 — Set the token
**Linux / macOS**
```bash
export GITHUB_TOKEN=ghp_your_token_here
python main.py
```

**Windows (PowerShell)**
```powershell
$env:GITHUB_TOKEN = "ghp_your_token_here"
python main.py
```

Alternatively, open `config.py` and paste the token directly into `GITHUB_TOKEN`
(do **not** commit this to a public repository).

---

## Project structure

```
github_analyzer/
├── main.py                  # Entry point
├── config.py                # Token, constants, cache TTL
├── exceptions.py            # Custom exception hierarchy
├── requirements.txt
├── api/
│   └── github_client.py     # GitHubClient — API calls, pagination, error handling
├── core/
│   ├── analyzer.py          # Analyzer — stats, regex filtering
│   ├── cache_manager.py     # CacheManager — JSON-on-disk cache with TTL
│   ├── report_exporter.py   # ReportExporter — JSON and CSV file export
│   └── visualizer.py        # Visualizer — matplotlib charts embedded in Tkinter
├── gui/
│   ├── main_window.py       # MainWindow — app shell, search, background threads
│   ├── commits_tab.py       # CommitsTab — history table + charts
│   ├── contributors_tab.py  # ContributorsTab — leaderboard + charts
│   └── reports_tab.py       # ReportsTab — summary grid + export buttons
└── data/
    └── cache/               # Auto-created cache files (gitignored)
```

---

## Usage

1. Run `python main.py`
2. Type `owner/repo` in the search bar (e.g. `torvalds/linux`)
3. Click **Analyse** — data loads in the background
4. Use the **Filter commits (regex)** bar to narrow commits by message
5. Switch branches via the dropdown
6. Visit the **Reports** tab to export JSON or CSV

---

## Assessment requirements checklist

| Requirement | Where implemented |
|---|---|
| Python 3.x | Entire codebase |
| OOP with classes | `GitHubClient`, `Analyzer`, `CacheManager`, `ReportExporter`, `Visualizer`, all GUI classes |
| File handling | `CacheManager` (JSON read/write), `ReportExporter` (JSON + CSV export) |
| Exception handling | `exceptions.py` hierarchy; try/except in all I/O and API calls |
| External API | GitHub REST API v3 via `GitHubClient` |
| Regex | `Analyzer.filter_commits()` using `re.compile` |
| GUI | Tkinter + ttk with `ttk.Notebook`, `Treeview`, `PanedWindow` |
| Visualisations | matplotlib charts embedded via `FigureCanvasTkAgg` |
| Version control | Git (see repository) |
