"""The plugin's Python must parse as Python 3.8 (DECISIONS §17). CI's 3.8 job runs every unit test too; neither
catches a 3.9+ library call on a path the tests don't run."""

import ast
import os
import unittest

import plugin_support as ps


def plugin_sources():
    for dirpath, _, names in os.walk(os.path.join(ps.REPO, "solution")):
        for n in names:
            if n.endswith(".py"):
                yield os.path.join(dirpath, n)


class Py38(unittest.TestCase):
    def test_there_is_plugin_code(self):
        self.assertTrue(list(plugin_sources()))

    def test_every_source_parses_as_3_8(self):
        for path in plugin_sources():
            with self.subTest(path=os.path.relpath(path, ps.REPO)):
                with open(path, encoding="utf-8") as f:
                    ast.parse(f.read(), filename=path, feature_version=(3, 8))


if __name__ == "__main__":
    unittest.main()
