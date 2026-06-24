class AppError(Exception):
    """Base exception for all application errors."""


# ── API errors ─────────────────────────────────────────────────────────────────

class APIError(AppError):
    """Raised when the GitHub API returns an unexpected response."""

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class RateLimitError(APIError):
    """Raised when the GitHub API rate limit is exceeded."""

    def __init__(self, reset_timestamp: int | None = None) -> None:
        super().__init__("GitHub API rate limit exceeded.", status_code=403)
        self.reset_timestamp = reset_timestamp


class AuthenticationError(APIError):
    """Raised when the token is missing or invalid."""

    def __init__(self) -> None:
        super().__init__("GitHub token is missing or invalid.", status_code=401)


class RepoNotFoundError(APIError):
    """Raised when the requested repository does not exist."""

    def __init__(self, repo: str) -> None:
        super().__init__(f"Repository '{repo}' not found.", status_code=404)
        self.repo = repo


# ── File / cache errors ────────────────────────────────────────────────────────

class CacheError(AppError):
    """Raised on any cache read/write failure."""


class ExportError(AppError):
    """Raised when a report cannot be written to disk."""
