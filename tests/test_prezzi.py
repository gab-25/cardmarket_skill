import sys
import unittest
from decimal import Decimal as D
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / ".claude/skills/cardmarket/scripts"))
from prezzi import denaro, proposta  # noqa: E402

LISTINO = {
    1: {"trend": 1.0, "trend-foil": 5.0},
    2: {"trend": None, "trend-foil": 0.004},
    3: {"trend": 0.01},
    4: {"trend": 1.3},
}


def prova(id_product, prezzo, foil=False):
    return proposta({"idProduct": id_product, "prezzo": prezzo, "foil": foil}, LISTINO, D("0.02"), D(30))


class Denaro(unittest.TestCase):
    def test_formati(self):
        for testo, atteso in [("99,00 €", "99.00"), ("1.234,50 €", "1234.50"), ("€ 12.34", "12.34"), ("1.234 €", "1234.00"), ("0,5", "0.50")]:
            self.assertEqual(denaro(testo), D(atteso))
        self.assertIsNone(denaro("—"))


class Proposta(unittest.TestCase):
    def test_normale_e_foil(self):
        self.assertEqual(prova(1, "0,90 €"), (D("0.90"), D("1.00"), "+11%"))
        self.assertEqual(prova(1, "5,00 €", foil=True)[1:], (D("5.00"), "invariato"))

    def test_senza_prezzo_utile(self):
        self.assertEqual(prova(9, "1,00 €")[1:], (None, "non nel listino"))
        self.assertEqual(prova(None, "1,00 €")[1:], (None, "non nel listino"))
        self.assertEqual(prova(2, "1,00 €")[1:], (None, "senza trend"))
        self.assertEqual(prova(2, "1,00 €", foil=True)[1:], (None, "senza trend"))

    def test_minimo(self):
        self.assertEqual(prova(3, "0,02 €")[1:], (D("0.02"), "invariato"))

    def test_soglia(self):
        self.assertNotIn("CONTROLLARE", prova(4, "1,00 €")[2])
        self.assertIn("CONTROLLARE", prova(1, "0,50 €")[2])


if __name__ == "__main__":
    unittest.main()
