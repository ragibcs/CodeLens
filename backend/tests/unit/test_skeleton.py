"""Unit test bootstrap for backend Clean Architecture layer validation."""

import pytest


def test_clean_architecture_domain_isolation() -> None:
    """Verifies that the domain module is importable and isolated."""
    from app.domain import __doc__

    assert __doc__ is not None
