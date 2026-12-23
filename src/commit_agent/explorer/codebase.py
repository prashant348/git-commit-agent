import re
from pathlib import Path


class CodebaseExplorer:
    """Explores source files and retrieves relevant codebase context."""

    IGNORE_DIRS = {
        ".git",
        ".venv",
        "venv",
        "__pycache__",
        "node_modules",
        "dist",
        "build",
        ".next",
        ".idea",
        ".vscode",
        "target",
        "coverage",
    }

    IGNORE_FILES = {
        ".env",
        ".env.local",
        ".env.production",
    }

    SUPPORTED_EXTENSIONS = {
        ".py",
        ".js",
        ".jsx",
        ".ts",
        ".tsx",
        ".go",
        ".rs",
        ".java",
        ".c",
        ".cpp",
        ".h",
        ".css",
        ".scss",
        ".html",
        ".json",
        ".yaml",
        ".yml",
        ".toml",
        ".md",
        ".sql",
    }

    def __init__(self, repo_path: str = "."):
        self.repo_path = Path(repo_path).resolve()

        if not self.repo_path.is_dir():
            raise RuntimeError("Repository directory does not exist.")

    def is_ignored(self, path: Path) -> bool:
        """Check whether a path should be ignored."""

        if any(part in self.IGNORE_DIRS for part in path.parts):
            return True

        if path.name in self.IGNORE_FILES:
            return True

        return False

    def list_files(self) -> list[str]:
        """Discover supported source files in the repository."""

        files: list[str] = []

        for path in self.repo_path.rglob("*"):
            if not path.is_file():
                continue

            relative_path = path.relative_to(self.repo_path)

            if self.is_ignored(relative_path):
                continue

            if path.suffix.lower() not in self.SUPPORTED_EXTENSIONS:
                continue

            files.append(relative_path.as_posix())

        return sorted(files)

    def read_file(self, file_path: str) -> str:
        """Read a source file safely within the repository."""

        path = (self.repo_path / file_path).resolve()

        if not path.is_relative_to(self.repo_path):
            raise ValueError("Access outside repository is not allowed.")

        if not path.is_file():
            raise FileNotFoundError(f"File not found: {file_path}")

        if self.is_ignored(path.relative_to(self.repo_path)):
            raise ValueError("Access to ignored files is not allowed.")

        if path.suffix.lower() not in self.SUPPORTED_EXTENSIONS:
            raise ValueError("Unsupported file type.")

        if path.stat().st_size > 200_000:
            raise ValueError("File is too large to read.")

        return path.read_text(encoding="utf-8", errors="replace")

    def extract_imports(self, content: str, extension: str) -> list[str]:
        """Extract import statements from common programming languages."""

        patterns = {
            ".py": r"^\s*(?:from\s+[\w.]+\s+import|import\s+[\w.]+)",
            ".js": r"^\s*import\s+.*?from\s+['\"].+?['\"]|^\s*require\(['\"].+?['\"]\)",
            ".jsx": r"^\s*import\s+.*?from\s+['\"].+?['\"]|^\s*require\(['\"].+?['\"]\)",
            ".ts": r"^\s*import\s+.*?from\s+['\"].+?['\"]|^\s*import\s+['\"].+?['\"]",
            ".tsx": r"^\s*import\s+.*?from\s+['\"].+?['\"]|^\s*import\s+['\"].+?['\"]",
            ".go": r'^\s*"[^"]+"\s*$',
            ".rs": r"^\s*(?:use|mod)\s+[\w:]+",
            ".java": r"^\s*import\s+[\w.*]+;",
        }

        pattern = patterns.get(extension.lower())

        if not pattern:
            return []

        return [
            line.strip()
            for line in content.splitlines()
            if re.search(pattern, line)
        ]

    def get_file_context(self, file_path: str) -> dict[str, str | list[str]]:
        """Retrieve source code and imports for a file."""

        content = self.read_file(file_path)

        context: dict[str, str | list[str]] = {
            "path": file_path,
            "content": content,
            "imports": self.extract_imports(
                content,
                Path(file_path).suffix,
            ),
        }
        return context