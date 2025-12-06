#!/usr/bin/env python3
"""Run all tests for the trading system."""
import sys
import pytest

def run_tests():
    """Run all tests and return the exit code."""
    # Run pytest with the same arguments as the command line
    return pytest.main(["--cov=ib_trader", "--cov-report=term-missing", "tests/"] + sys.argv[1:])

if __name__ == "__main__":
    sys.exit(run_tests())
