import json
import tempfile
import unittest
from pathlib import Path

from mods.ndu import MODELS, csv_to_json, parse_csv


class NanoDropTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "test.CSV"

    def export(self, app, metadata=""):
        self.path.write_text(
            f"Application:\t{app}\n{metadata}"
            "#\tDate\tSample Name\tng/\u03bcL\tA260/A280\tA260/A230\tA260\tA280\t260\t220\n"
            "1\t11/09/2026 16:38\t001\t10\t2\t\t0.2\t0.1\t0.2\t0.5\n",
            encoding="utf-16",
        )

    def test_common_layout(self):
        for app in ("RNA", "ssDNA", "dsDNA"):
            self.export(app.lower())
            for model in MODELS:
                with self.subTest(app=app, model=model):
                    output = csv_to_json(self.path, self.path.with_suffix(".json"), model=model)
                    run = json.loads(output.read_text(encoding="utf8"))
                    self.assertEqual((run["instrument"], run["application"]), (model, app))
                    self.assertEqual(run["wavelength_nm"], [220, 260])
                    m = run["measurements"][0]
                    self.assertEqual(m["sample_name"], "001")
                    self.assertEqual(m["spectrum_absorbance"], [0.5, 0.2])
                    self.assertIsNone(m["a260_a230"])

    def test_model(self):
        self.export("RNA")
        self.assertEqual(parse_csv(self.path)["instrument"], "NanoDrop (unknown model)")
        self.export("RNA", "Model:\tOneC\n")
        self.assertEqual(parse_csv(self.path)["instrument"], "NanoDrop OneC")
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            parse_csv(self.path, model="Ultra")

    def test_serial_identification(self):
        self.export("RNA", "Serial Number:\tnuc1234567\n")
        run = parse_csv(self.path)
        self.assertEqual(run["instrument"], "NanoDrop UltraC")
        self.assertEqual(run["metadata"]["Serial Number"], "nuc1234567")
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            parse_csv(self.path, model="One")
        self.export("RNA", "Serial Number:\tXYZ1234567\n")
        self.assertEqual(parse_csv(self.path)["instrument"], "NanoDrop (unknown model)")

    def test_rejections(self):
        with self.assertRaisesRegex(ValueError, "CSV"):
            parse_csv(self.path.with_suffix(".ndu"))
        self.export("Unknown")
        with self.assertRaisesRegex(ValueError, "application"):
            parse_csv(self.path)
        with self.assertRaisesRegex(ValueError, "model"):
            parse_csv(self.path, model="Other")
