import sys
import unittest
from decimal import Decimal as D
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / ".claude/skills/cardmarket/scripts"))
from prices import money, parse, propose  # noqa: E402

GUIDE = {
    1: {"trend": 1.0, "trend-foil": 5.0},
    2: {"trend": None, "trend-foil": 0.004},
    3: {"trend": 0.01},
    4: {"trend": 1.3},
    5: {"trend": 0.24},
    6: {"trend": 0.25},
}


def run(id_product, price, foil="N", other=""):
    offer = {"idProduct": id_product, "price": price, "foil": foil, "other": other}
    return propose(offer, GUIDE, D("0.05"), D(30), D("0.20"))


class Money(unittest.TestCase):
    def test_formats(self):
        for text, expected in [("99,00 €", "99.00"), ("1.234,50 €", "1234.50"), ("€ 12.34", "12.34"), ("1.234 €", "1234.00"), ("0,5", "0.50")]:
            self.assertEqual(money(text), D(expected))
        self.assertIsNone(money("—"))


class Propose(unittest.TestCase):
    def test_regular_and_foil(self):
        self.assertEqual(run(1, "0,90 €"), (D("0.90"), D("1.00"), "+11%"))
        self.assertEqual(run(1, "5,00 €", foil="Y")[1:], (D("5.00"), "unchanged"))

    def test_no_usable_price(self):
        self.assertEqual(run(9, "1,00 €")[1:], (None, "not in the guide"))
        self.assertEqual(run(None, "1,00 €")[1:], (None, "not in the guide"))
        self.assertEqual(run(2, "1,00 €")[1:], (None, "no trend"))
        self.assertEqual(run(2, "1,00 €", foil="Y")[1:], (None, "no trend"))

    def test_minimum(self):
        self.assertEqual(run(3, "0,05 €")[1:], (D("0.05"), "unchanged"))

    def test_threshold(self):
        self.assertNotIn("CHECK", run(4, "1,00 €")[2])
        self.assertIn("CHECK", run(1, "0,50 €")[2])
        self.assertIn("CHECK", run(1, "1,80 €")[2])

    def test_gap(self):
        self.assertNotIn("CHECK", run(5, "0,05 €")[2])
        self.assertIn("CHECK", run(6, "0,05 €")[2])

    def test_attributes(self):
        self.assertEqual(run(1, "0,90 €", foil="?")[1:], (None, "foil unreadable"))
        self.assertIn("CHECK", run(1, "0,90 €", other="Signed")[2])


class Parse(unittest.TestCase):
    ROW = "22|319744|Llanowar Elves|Dominaria|NM|English|N|99,00 €|1|"

    def test_json_and_text(self):
        self.assertEqual(parse(f'["{self.ROW}"]'), parse(self.ROW + "\n"))
        self.assertEqual(parse(self.ROW)[0]["idProduct"], 319744)

    def test_broken_row(self):
        with self.assertRaises(SystemExit):
            parse("22|319744|Llanowar")


if __name__ == "__main__":
    unittest.main()
