import json
import tempfile
import unittest
from pathlib import Path

import fit


class Decide(unittest.TestCase):
    stock = fit.load_stock()

    def test_real_hole_4mm_is_stock(self):
        dec, part = fit.decide(4.0, self.stock)
        self.assertEqual(dec, "stock")
        self.assertEqual(part["id"], "B0DP2Y3VMF")

    def test_example_3_5_is_custom(self):
        self.assertEqual(fit.decide(3.5, self.stock), ("custom", None))

    def test_out_of_range(self):
        self.assertEqual(fit.decide(6.0, self.stock)[0], "unsupported")

    def test_stock_has_no_price(self):
        self.assertNotIn("$", fit.STOCK.read_text())


class Records(unittest.TestCase):
    def run_decide(self, tmp, *args):
        fit.main(["decide", *args, "--out", str(tmp / "a")])
        return json.loads((tmp / "a" / "fit.json").read_text())

    def test_custom_record_and_rebuild(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            rec = self.run_decide(t, "--fixture", "ex", "--example", "--d", "3.5", "--d-source", "example value")
            self.assertTrue(rec["example"])
            self.assertEqual(rec["fit_status"], "untested")
            self.assertIsNone(rec["stem_held"])
            self.assertEqual(rec["sizes_not_held"], [])
            self.assertEqual(rec["plug_scad_sha256"], fit.sha256(fit.MODEL))
            fit.main(["rebuild", "--record", str(t / "a" / "fit.json"), "--out", str(t / "b")])
            b = json.loads((t / "b" / "fit.json").read_text())
            self.assertTrue(b["matches_record"])
            self.assertEqual((b["d"], b["fit_allowance"]), (3.5, 0.0))

    def test_stock_record_has_no_files(self):
        with tempfile.TemporaryDirectory() as t:
            rec = self.run_decide(Path(t), "--fixture", "wall", "--d", "4", "--d-source", "about 4 mm, estimated from photo")
            self.assertEqual(rec["decision"], "stock")
            self.assertEqual(rec["artifacts"], {})
            self.assertFalse(rec["example"])


if __name__ == "__main__":
    unittest.main()
