"""Regressionstests mit der freigegebenen Referenz, ohne Schreibzugriff auf sie."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import tempfile
import unittest

import pruefen


class Kanontest(unittest.TestCase):
    pfad = Path(__file__).resolve().parents[2] / "AURELIEN-CANON-BIBLE.md"

    def vergleichen(self, vor, nach, fehler):
        alt = self.pfad.read_text(encoding="utf-8")
        self.assertTrue(vor in alt, "Teststelle fehlt in der Referenz")
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(StringIO()) as ausgabe:
            neu = Path(tmp, "vorschlag.md")
            neu.write_text(alt.replace(vor, nach, 1), encoding="utf-8")
            self.assertEqual(pruefen.main([self.pfad, neu]), fehler)
        return ausgabe.getvalue()

    def test_referenz(self):
        self.assertIn("unverändert", self.vergleichen("", "", 0))

    def test_text_meldet_kennung_ohne_fremdinhalt(self):
        protokoll = self.vergleichen("### P-01 · ", "### P-01 · ::error::", 0)
        self.assertIn("P-01", protokoll)
        self.assertNotIn("::error::", protokoll)

    def test_struktur_und_summen(self):
        for vorher, nachher in [
            ("### P-01 · ", "### P-02 · "),
            ("## 20. ", "## 21. "),
            ("](#k10)", "](#nicht-vorhanden)"),
            ("| NUB | 10,1 %", "| NUB || 10,1 %"),
            ("| 17.017 |", "| 17.018 |"),
            ("| 33, 35, 36 |", "| 33, 35, 35 |"),
            ("46,8 / 94", "46,8 / 93"),
            ("| 23,3 % | +13,2 | 47 |", "| 23,3 % | +13,2 | 46 |"),
            ("| 43,8 % | 59,8 % |", "| 43,8 % | 59,9 % |"),
            ("| **153** | **44** |", "| **154** | **43** |"),
            ("| 54,6 | 400.000 |", "| 54,7 | 400.000 |"),
        ]:
            with self.subTest(vorher=vorher):
                self.vergleichen(vorher, nachher, 1)


if __name__ == "__main__":
    unittest.main()
