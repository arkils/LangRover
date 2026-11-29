"""Import check for the installed package. Does not start a decision cycle."""

from langrover.app import main
from langrover import __version__


def test_package_imports():
    assert __version__ == "0.1.0"
    assert callable(main)
