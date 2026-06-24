import os

# ── GitHub API ─────────────────────────────────────────────────────────────────
GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN", "")
GITHUB_API_BASE: str = "https://api.github.com"
REQUEST_TIMEOUT: int = 15
MAX_PAGES: int = 20

# ── Cache ──────────────────────────────────────────────────────────────────────
CACHE_DIR: str = os.path.join(os.path.dirname(__file__), "data", "cache")
CACHE_TTL_SECONDS: int = 3600      # 1 hour — re-fetch after this

# ── Reports ────────────────────────────────────────────────────────────────────
REPORTS_DIR: str = os.path.join(os.path.dirname(__file__), "reports")

# ── GUI ────────────────────────────────────────────────────────────────────────
APP_TITLE: str = "GitHub Repository Analyzer"
WINDOW_SIZE: str = "1200x750"
THEME: str = "clam"

# ── Regex defaults ─────────────────────────────────────────────────────────────
DEFAULT_COMMIT_FILTER: str = r".*"
