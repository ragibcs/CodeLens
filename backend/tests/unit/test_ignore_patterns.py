"""Unit tests for IgnorePatternMatcher utility."""

from pathlib import Path

from app.infrastructure.scanning.ignore_patterns import IgnorePatternMatcher


def test_ignore_pattern_matcher_custom_patterns() -> None:
    patterns = [
        "node_modules/**",
        "dist/**",
        "*.min.js",
        "vendor/*",
        "*.pyc",
    ]
    matcher = IgnorePatternMatcher(patterns)

    assert matcher.is_ignored("node_modules/express/index.js") is True
    assert matcher.is_ignored("dist/bundle.js") is True
    assert matcher.is_ignored("src/utils.min.js") is True
    assert matcher.is_ignored("vendor/lib.py") is True
    assert matcher.is_ignored("app/main.pyc") is True

    assert matcher.is_ignored("src/main.py") is False
    assert matcher.is_ignored("package.json") is False


def test_ignore_pattern_matcher_from_yaml_file(tmp_path: Path) -> None:
    yaml_file = tmp_path / "scan_ignore_patterns.yaml"
    yaml_file.write_text("ignore_patterns:\n  - '.venv/**'\n  - '*.log'\n", encoding="utf-8")

    matcher = IgnorePatternMatcher.from_yaml_file(yaml_file)

    assert matcher.is_ignored(".venv/lib/python/site.py") is True
    assert matcher.is_ignored("app.log") is True
    assert matcher.is_ignored("src/app.py") is False
