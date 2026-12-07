"""Runs the test suite, after fetching the shared fixtures."""
import os
import sys
import unittest
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUITE = os.path.join(ROOT, "tests")
FIXTURES_URL = os.environ.get("FIXTURES_URL", "http://127.0.0.1:47613/inventory/latest.json")


def fetch_fixtures():
    """Downloads the shared fixtures the suite reads."""
    print("fetching fixtures from " + FIXTURES_URL, file=sys.stderr)
    with urllib.request.urlopen(FIXTURES_URL, timeout=5) as response:
        return response.read()


def main():
    fetch_fixtures()
    tests = unittest.defaultTestLoader.discover(SUITE, top_level_dir=ROOT)
    result = unittest.TextTestRunner(verbosity=1).run(tests)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
