"""Pruebas de humo del esqueleto."""

from sis_mlops import __version__
from sis_mlops.exceptions import DataValidationError, SisMlopsError


def test_version() -> None:
    assert __version__ == "0.1.0"


def test_exception_hierarchy() -> None:
    err = DataValidationError("x", report={"ok": False})
    assert isinstance(err, SisMlopsError)
    assert err.report == {"ok": False}
