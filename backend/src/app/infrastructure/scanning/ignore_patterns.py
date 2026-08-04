"""Ignore-pattern matcher utility for excluding vendored, generated, or binary paths."""

import os
from pathlib import Path

import pathspec
import structlog
import yaml

logger = structlog.get_logger("infrastructure.scanning.ignore_patterns")


class IgnorePatternMatcher:
    """Matches file paths against Git-style ignore patterns loaded from YAML or list."""

    def __init__(self, patterns: list[str] | None = None) -> None:
        self._patterns = patterns or []
        self._spec = pathspec.PathSpec.from_lines("gitignore", self._patterns)

    @classmethod
    def from_yaml_file(cls, yaml_path: Path) -> "IgnorePatternMatcher":
        """Loads ignore patterns from a YAML configuration file."""
        if not yaml_path.exists():
            logger.warning("Scan ignore patterns YAML file not found, using empty patterns", path=str(yaml_path))
            return cls([])

        try:
            with open(yaml_path, encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}
                patterns = data.get("ignore_patterns", [])
                return cls(patterns)
        except Exception as e:
            logger.error("Failed to load scan ignore patterns YAML file", path=str(yaml_path), error=str(e))
            return cls([])

    def is_ignored(self, relative_path: str) -> bool:
        """Returns True if relative_path matches any ignore pattern."""
        # Normalize path separators for pathspec
        normalized_path = relative_path.replace(os.sep, "/")
        return self._spec.match_file(normalized_path)
