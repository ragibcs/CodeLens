"""Programming language detector based on file extensions, filenames, and shebang line heuristics."""

import os
import re

# Extension mapping table (Linguist-style)
EXTENSION_MAP: dict[str, str] = {
    ".py": "Python",
    ".pyi": "Python",
    ".js": "JavaScript",
    ".mjs": "JavaScript",
    ".cjs": "JavaScript",
    ".jsx": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".go": "Go",
    ".rs": "Rust",
    ".java": "Java",
    ".kt": "Kotlin",
    ".kts": "Kotlin",
    ".c": "C",
    ".h": "C",
    ".cpp": "C++",
    ".hpp": "C++",
    ".cc": "C++",
    ".cxx": "C++",
    ".cs": "C#",
    ".rb": "Ruby",
    ".php": "PHP",
    ".swift": "Swift",
    ".scala": "Scala",
    ".dart": "Dart",
    ".r": "R",
    ".sh": "Shell",
    ".bash": "Shell",
    ".zsh": "Shell",
    ".html": "HTML",
    ".htm": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".less": "LESS",
    ".sql": "SQL",
    ".yaml": "YAML",
    ".yml": "YAML",
    ".json": "JSON",
    ".xml": "XML",
    ".md": "Markdown",
    ".markdown": "Markdown",
    ".proto": "Protocol Buffers",
    ".tf": "Terraform",
    ".graphql": "GraphQL",
    ".gql": "GraphQL",
    ".dockerfile": "Dockerfile",
    ".makefile": "Makefile",
    ".toml": "TOML",
}

FILENAME_MAP: dict[str, str] = {
    "dockerfile": "Dockerfile",
    "makefile": "Makefile",
    "cmakelists.txt": "CMake",
    "jenkinsfile": "Groovy",
    "vagrantfile": "Ruby",
    "gemfile": "Ruby",
    "rakefile": "Ruby",
}

SHEBANG_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"^#!\s*/.*\bpython[0-9.]*\b"), "Python"),
    (re.compile(r"^#!\s*/.*\bnode\b"), "JavaScript"),
    (re.compile(r"^#!\s*/.*\b(bash|sh|zsh)\b"), "Shell"),
    (re.compile(r"^#!\s*/.*\bruby\b"), "Ruby"),
    (re.compile(r"^#!\s*/.*\bperl\b"), "Perl"),
    (re.compile(r"^#!\s*/.*\bphp\b"), "PHP"),
]


class LanguageDetector:
    """Detects programming language from file paths, extensions, and content headers."""

    def detect_language(self, file_path: str, content: str | None = None) -> str:
        """Detects programming language for a given file path and optional content sample."""
        filename = os.path.basename(file_path).lower()

        # 1. Exact filename match
        if filename in FILENAME_MAP:
            return FILENAME_MAP[filename]

        # 2. Extension match
        _, ext = os.path.splitext(filename)
        if ext in EXTENSION_MAP:
            return EXTENSION_MAP[ext]

        # 3. Shebang heuristic from first line of content
        if content:
            first_line = content.splitlines()[0] if content.splitlines() else ""
            if first_line.startswith("#!"):
                for pattern, language in SHEBANG_PATTERNS:
                    if pattern.search(first_line):
                        return language

        return "Unknown"
