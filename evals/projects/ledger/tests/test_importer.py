import unittest

from books.importer.wire import from_minor, to_minor


class Importer(unittest.TestCase):
    def test_to_minor_rounds_half_up(self):
        self.assertEqual(to_minor(1.005), 101)

    def test_from_minor(self):
        self.assertEqual(from_minor(250), 2.5)
