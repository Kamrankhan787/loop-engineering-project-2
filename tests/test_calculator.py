import os
import sys

# Ensure root directory is in sys.path so pytest can locate src package
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.calculator import add, subtract, multiply


def test_add():
    """Verify addition logic."""
    assert add(2, 3) == 5
    assert add(-1, 1) == 0


def test_subtract():
    """Verify subtraction logic."""
    assert subtract(5, 3) == 2
    assert subtract(10, 15) == -5


def test_multiply():
    """Verify multiplication logic."""
    assert multiply(3, 4) == 12
    assert multiply(-2, 3) == -6
