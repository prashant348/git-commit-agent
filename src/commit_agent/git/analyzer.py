import subprocess
from pathlib import Path


class GitAnalyzer:
    """Analyzes Git repositories and retrieves change information."""

    def __init__(self, repo_path: str = "."):
        self.repo_path = Path(repo_path).resolve()

        if not self.is_git_repository():
            raise RuntimeError("Current directory is not inside a Git repository.")

    def _run_git(self, *args: str) -> str:
        """Execute a Git command and return its output."""

        result = subprocess.run(
            ["git", "-C", str(self.repo_path), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

        if result.returncode != 0:
            raise RuntimeError(result.stderr.strip() or "Git command failed.")

        return result.stdout.strip()

    def is_git_repository(self) -> bool:
        """Check whether the directory belongs to a Git repository."""

        result = subprocess.run(
            ["git", "-C", str(self.repo_path), "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
        )

        return result.returncode == 0

    def get_repo_root(self) -> str:
        """Return the Git repository root."""

        return self._run_git("rev-parse", "--show-toplevel")

    def get_git_status(self) -> dict[str, list[str]]:
        """Retrieve staged, modified and untracked files."""

        output = self._run_git("status", "--short")

        status: dict[str, list[str]] = {
            "staged": [],
            "modified": [],
            "untracked": [],
            "deleted": [],
        }

        for line in output.splitlines():
            if len(line) < 3:
                continue

            index_status = line[0]
            worktree_status = line[1]
            filename = line[3:]

            if index_status == "?" and worktree_status == "?":
                status["untracked"].append(filename)
                continue

            if "D" in (index_status, worktree_status):
                status["deleted"].append(filename)

            if index_status not in (" ", "?", "D"):
                status["staged"].append(filename)

            if worktree_status not in (" ", "?", "D"):
                status["modified"].append(filename)

        return status

    def get_staged_diff(self) -> str:
        """Retrieve changes currently staged for commit."""

        return self._run_git("diff", "--staged", "--no-ext-diff", "--no-color")

    def get_diff_stats(self) -> str:
        """Retrieve staged change statistics."""

        return self._run_git("diff", "--staged", "--stat")

    def get_recent_commits(self, limit: int = 5) -> list[str]:
        """Retrieve recent commit messages."""

        if limit < 1:
            raise ValueError("Commit limit must be greater than zero.")

        output = self._run_git(
            "log",
            f"-{limit}",
            "--pretty=format:%s",
        )

        return output.splitlines() if output else []