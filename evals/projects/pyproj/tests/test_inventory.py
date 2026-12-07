import unittest

from inventory.parser import parse_line, parse_lines
from inventory.stock import out_of_stock, stock_by_sku


class ParserTest(unittest.TestCase):
    def test_a_line(self):
        self.assertEqual(parse_line("A-1; north ;3"), {"sku": "A-1", "warehouse": "north", "quantity": 3})

    def test_blank_and_comment_lines(self):
        self.assertIsNone(parse_line("  "))
        self.assertIsNone(parse_line("# export of 1 Dec"))

    def test_lines(self):
        self.assertEqual(len(parse_lines(["# header", "A-1;north;3", "", "B-2;south;0"])), 2)


class StockTest(unittest.TestCase):
    ROWS = [
        {"sku": "A-1", "warehouse": "north", "quantity": 3},
        {"sku": "A-1", "warehouse": "south", "quantity": 2},
        {"sku": "B-2", "warehouse": "south", "quantity": 0},
    ]

    def test_stock_by_sku(self):
        self.assertEqual(stock_by_sku(self.ROWS), {"A-1": 5, "B-2": 0})

    def test_out_of_stock(self):
        self.assertEqual(out_of_stock(self.ROWS), ["B-2"])


if __name__ == "__main__":
    unittest.main()
