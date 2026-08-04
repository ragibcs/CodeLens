"""Unit tests for LanguageDetector utility."""

from app.infrastructure.scanning.language_detector import LanguageDetector


def test_language_detector_by_extension() -> None:
    detector = LanguageDetector()
    assert detector.detect_language("src/main.py") == "Python"
    assert detector.detect_language("src/index.ts") == "TypeScript"
    assert detector.detect_language("src/App.tsx") == "TypeScript"
    assert detector.detect_language("main.go") == "Go"
    assert detector.detect_language("lib.rs") == "Rust"
    assert detector.detect_language("index.js") == "JavaScript"
    assert detector.detect_language("styles.css") == "CSS"
    assert detector.detect_language("schema.sql") == "SQL"


def test_language_detector_by_filename() -> None:
    detector = LanguageDetector()
    assert detector.detect_language("Dockerfile") == "Dockerfile"
    assert detector.detect_language("sub/path/Makefile") == "Makefile"
    assert detector.detect_language("CMakeLists.txt") == "CMake"


def test_language_detector_by_shebang() -> None:
    detector = LanguageDetector()
    python_script = "#!/usr/bin/env python3\nprint('hello')"
    shell_script = "#!/bin/bash\necho hello"
    ruby_script = "#!/usr/bin/env ruby\nputs 'hello'"

    assert detector.detect_language("script_without_ext", content=python_script) == "Python"
    assert detector.detect_language("cli_tool", content=shell_script) == "Shell"
    assert detector.detect_language("runner", content=ruby_script) == "Ruby"


def test_language_detector_unknown_fallback() -> None:
    detector = LanguageDetector()
    assert detector.detect_language("data.custom_ext_123") == "Unknown"
    assert detector.detect_language("no_ext_no_shebang", content="plain text file") == "Unknown"
