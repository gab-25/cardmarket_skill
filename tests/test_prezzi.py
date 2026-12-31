import sys
import unittest
from decimal import Decimal as D
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / ".claude/skills/cardmarket/scripts"))
from prezzi import denaro, leggi, proposta  # noqa: E402

LISTINO = {
    1: {"trend": 1.0, "trend-foil": 5.0},
    2: {"trend": None, "trend-foil": 0.004},
    3: {"trend": 0.01},
    4: {"trend": 1.3},
}


def prova(id_product, prezzo, foil=False, altro="", segno=None):
    return proposta({"idProduct": id_product, "prezzo": prezzo, "foil": segno or ("S" if foil else "N"), "altro": altro}, LISTINO, D("0.05"), D(30), D("0.20"))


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
        self.assertEqual(prova(3, "0,05 €")[1:], (D("0.05"), "invariato"))

    def test_soglia(self):
        self.assertNotIn("CONTROLLARE", prova(4, "1,00 €")[2])
        self.assertIn("CONTROLLARE", prova(1, "0,50 €")[2])
        self.assertIn("CONTROLLARE", prova(1, "1,80 €")[2])

    def test_scarto(self):
        listino = {1: {"trend": 0.24}, 2: {"trend": 0.25}}
        for id_product, segnalata in [(1, False), (2, True)]:
            i = {"idProduct": id_product, "prezzo": "0,05 €", "foil": "N", "altro": ""}
            self.assertEqual("CONTROLLARE" in proposta(i, listino, D("0.05"), D(30), D("0.20"))[2], segnalata)

    def test_attributi(self):
        self.assertEqual(prova(1, "0,90 €", segno="?")[1:], (None, "foil non leggibile"))
        self.assertIn("CONTROLLARE", prova(1, "0,90 €", altro="Signed")[2])


class Leggi(unittest.TestCase):
    RIGA = "22|319744|Llanowar Elves|Dominaria|NM|English|N|99,00 €|1|"

    def test_json_e_testo(self):
        self.assertEqual(leggi(f'["{self.RIGA}"]'), leggi(self.RIGA + "\n"))
        self.assertEqual(leggi(self.RIGA)[0]["idProduct"], 319744)

    def test_riga_rotta(self):
        with self.assertRaises(SystemExit):
            leggi("22|319744|Llanowar")


if __name__ == "__main__":
    unittest.main()
