import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from mods.qc_report import load_report, render_html
from mods.qc_sections import matches_project, platform_details
from mods.ndu_report import create_sample_manifest, export_time, fixed


class ReportTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.manifest = Path(tmp.name) / "manifest.csv"
        self.header = "project_number,platform,application,report\n"
        self.entry = "M1,nanodrop,rna,original sample qc\n"
        run = dict(instrument="NanoDrop", metadata={"Application": "RNA"},
                   measurement_count=1, measurements=[dict(
                       measurement_index=1, measured_at="2026-11-09T16:38:00",
                       sample_name="<A>", concentration_ng_ul=0,
                       a260_a280=2, a260_a230=None)])
        self.parsed = self.manifest.parent / "parsed"
        self.parsed.mkdir()
        for name in ("a", "b"):
            run["source_file"] = name + ".csv"
            (self.parsed / (name + ".json")).write_text(json.dumps(run))

    def test_selection_and_repeats(self):
        self.manifest.write_text(self.header + self.entry +
                                 "M2,nanodrop,rna,original sample qc\n"
                                 "M1,TS,rna,library qc\n"
                                 "M1,qubit,dsDNA,original sample qc\n" + self.entry)
        with self.assertRaisesRegex(ValueError, "QC_PROJECT"):
            load_report(manifest=self.manifest)
        data = load_report("M1", manifest=self.manifest)
        self.assertEqual((data["count"], data["name_count"]), (2, 1))
        html = render_html(data)
        self.assertEqual([run["source_file"] for run in data["runs"]], ["a.csv", "b.csv"])
        self.assertNotIn("b.csv", html)
        self.assertNotIn("USB 내보내기", html)
        self.assertEqual(html.count("&lt;A&gt;"), 2)
        self.assertEqual(html.count("<td>2.000</td>\n<td>—</td>\n<td>0.0</td>"), 2)

    def test_sample_manifest(self):
        self.manifest.write_text(self.header + self.entry)
        path = self.manifest.parent / "ndu/sample_manifest.csv"
        runs = load_report("M1", manifest=self.manifest)["runs"]
        create_sample_manifest(path, runs)
        with self.assertRaises(FileExistsError):
            create_sample_manifest(path, runs)
        content = path.read_text(encoding="utf-8-sig")
        self.assertTrue(content.startswith("source_file,measurement_index,sample_name,volume_ul,result,note\n"))
        content = content.replace("b.csv,1,<A>,,,", "b.csv,1,<A>,12.5,<OK>,low A260/A230")
        path.write_text(content, encoding="utf-8")
        data = load_report("M1", manifest=self.manifest)
        self.assertEqual(data["runs"][0]["measurements"][0]["note"], "")
        html = render_html(data)
        self.assertIn("<td>12.5</td><td>0.0</td>", html)
        self.assertIn('<td data-field="result">&lt;OK&gt;</td><td data-field="note">low A260/A230</td>', html)
        for invalid in (content.replace("12.5", "-1"), content + "a.csv,1,<A>,,x\n",
                        content.replace("<A>", "B")):
            path.write_text(invalid, encoding="utf-8")
            with self.assertRaises(ValueError):
                load_report("M1", manifest=self.manifest)

    def test_default_nanodrop_names(self):
        self.manifest.write_text(self.header + self.entry)
        path = self.parsed / "a.json"
        parsed = json.loads(path.read_text())
        samples = self.manifest.with_name("sample_manifest.csv")
        samples.write_text("source_file,measurement_index,sample_name,volume_ul,result,note\n"
                           "a,1,2605001N,20,OK,checked\n")
        for label in ("Sample 1", "Sample 2", "named"):
            parsed["measurements"][0].update(sample_name=label, concentration_ng_ul=332.39)
            path.write_text(json.dumps(parsed))
            if label != "Sample 1":
                with self.assertRaisesRegex(ValueError, "mismatched sample"):
                    load_report("M1", manifest=self.manifest)
                continue
            data = load_report("M1", manifest=self.manifest)
            first, second = [run["measurements"][0] for run in data["runs"]]
            self.assertEqual((first["sample_name"], first["result"], first["note"]),
                             ("2605001N", "OK", "checked"))
            self.assertEqual(second["volume_ul"], "")
            self.assertIn("<td>20</td><td>6,647.8</td>", render_html(data))

    def test_manifest_combines_remeasurements_in_order(self):
        self.manifest.write_text(self.header + self.entry)
        self.manifest.with_name("sample_manifest.csv").write_text(
            "source_file,measurement_index,sample_name,volume_ul,result,note\n"
            "b,1,<A>,20,retest,\na,1,<A>,20,original,\n")
        path = self.parsed / "a.json"
        run = json.loads(path.read_text())
        run["measurements"].append(dict(run["measurements"][0], measurement_index=2,
                                        sample_name="excluded"))
        run["measurement_count"] = 2
        path.write_text(json.dumps(run))
        data = load_report("M1", manifest=self.manifest)
        html = render_html(data)
        self.assertEqual(data["count"], 2)
        self.assertEqual(html.count('class="ndu"'), 1)
        self.assertLess(html.index(">retest<"), html.index(">original<"))
        self.assertNotIn("excluded", html)
        self.assertIn("<tr><td>2</td>\n<td>&lt;A&gt;", html)

    def test_display_and_export(self):
        self.assertEqual(fixed(352.15, 1), "352.2")
        self.assertEqual(fixed(2.1154, 3), "2.115")
        self.assertEqual(export_time("RNA 2026_11_09 04_38_06 PM_20261109165516.csv"),
                         "2026-11-09 16:55:16")
        self.assertIsNone(export_time("RNA_20261309165516.csv"))

    def test_duplicate_and_application_filter(self):
        self.manifest.write_text(self.header + self.entry)
        (self.parsed / "duplicate.json").write_bytes((self.parsed / "a.json").read_bytes())
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            load_report("M1", manifest=self.manifest)
        with self.assertRaisesRegex(ValueError, "No QC"):
            load_report("M2", manifest=self.manifest)
        self.manifest.write_text(self.header + self.entry.replace("rna", "dsDNA"))
        with self.assertRaisesRegex(ValueError, "No QC"):
            load_report("M1", "dsDNA", self.manifest)

    def test_project_folders_and_shared_methods(self):
        root = self.manifest.parent
        for project in ("M1", "M2"):
            folder = root / project
            folder.mkdir()
            (folder / "qc_manifest.csv").write_text(
                self.header + self.entry.replace("M1", project))
            (folder / "parsed").mkdir()
            (folder / "parsed/a.json").write_bytes((self.parsed / "a.json").read_bytes())
        with patch("mods.qc_report.DATA", root):
            with self.assertRaisesRegex(ValueError, "QC_PROJECT"):
                load_report()
            html = render_html(load_report("M1"))
            self.assertIn("<td>M1</td>", html)
            self.assertIn("Purity Assessment", html)
            self.assertNotIn("Concentration Assessment", html)
            self.assertNotIn("TapeStation", html)
            from mods.ndu_sources import _inside
            with self.assertRaisesRegex(ValueError, "outside project"):
                _inside(root / "M1", root / "M2/parsed/a.json")

    def test_summary_strings_and_existing_project_samples(self):
        self.manifest.write_text(self.header + self.entry)
        self.manifest.with_name("summary_manifest.csv").write_text(
            "관리번호,연구책임자,주문일자,인계일,실험일,샘플 수,적합,확인필요,부적합,application\n"
            "M1,A&B,26.01.05,2026/01/06,20260107,009,0,01,8,RNA\n", encoding="utf-8-sig")
        self.manifest.with_name("sample_manifest.csv").write_text(
            "source_file,measurement_index,sample_name,volume_ul,result\na.csv,1,<A>,20,OK\n")
        html = render_html(load_report("M1", manifest=self.manifest))
        self.assertIn("<td>M1</td><td>A&amp;B</td><td>26.01.05</td>", html)
        self.assertIn("<td>2026/01/06</td><td>20260107</td><td>009</td><td>0</td><td>01</td>", html)
        self.assertIn('<td data-field="result">OK</td><td data-field="note">—</td>', html)
        self.assertLess(html.index("확인필요</th>"), html.index("본 QC는"))
        self.assertLess(html.index("본 QC는"), html.index("QC Result of RNA"))

    def test_optional_platforms_and_method_numbering(self):
        root = self.manifest.parent
        for name in ("ts", "qubit"):
            for app in ("rna", "dna"):
                folder = root / name / app
                folder.mkdir(parents=True)
                (folder / "results.csv").write_text("Sample,Value\nX,0.010\n")
        entries = ("M1,TS,RNA,original sample qc\n"
                   "M1,qubit,RNA,original sample qc\n")
        self.manifest.write_text(self.header + entries + self.entry)
        html = render_html(load_report("M1", manifest=self.manifest))
        self.assertLess(html.index('class="nanodrop"'), html.index('class="qubit"'))
        self.assertLess(html.index('class="qubit"'), html.index('class="tapestation"'))
        self.assertIn("3. Measurement Principle", html)
        self.assertIn("5. Quality Assessment Criteria", html)
        self.assertEqual(html.count("<aside>"), 1)
        self.assertLess(html.index("5. Quality Assessment Criteria"), html.index("NanoDrop 기반 purity"))
        self.assertNotIn("Library Profile", html)
        self.manifest.write_text(self.header + entries.replace("RNA", "DNA") +
                                 "M1,nanodrop,DNA,original sample qc\n")
        html = render_html(load_report("M1", manifest=self.manifest))
        self.assertIn("QC Result of DNA", html)
        self.assertNotIn("Purity Assessment", html)
        self.assertIn("3. Quality Assessment Criteria", html)
        self.assertIn("<td>0.010</td>", html)

    def test_sample_table_amount_and_note(self):
        self.manifest.write_text(self.header + self.entry)
        path = self.parsed / "a.json"
        parsed = json.loads(path.read_text())
        parsed["measurements"][0]["concentration_ng_ul"] = 362.62
        path.write_text(json.dumps(parsed))
        samples = self.manifest.with_name("sample_manifest.csv")
        for volume, expected in (("20", "7,252.4"), ("3000", "1,087,860.0"), ("0", "0.0"), ("", "—")):
            samples.write_text("source_file,measurement_index,sample_name,volume_ul,note\n"
                               f"a,1,<A>,{volume},x&y\n")
            html = render_html(load_report("M1", manifest=self.manifest))
            self.assertIn(f"<td>{volume or '—'}</td>", html)
            self.assertIn(f"<td>{expected}</td>", html)
            self.assertIn('<td data-field="result">—</td><td data-field="note">x&amp;y</td>', html)
            self.assertIn('<th rowspan="2" colspan="2">Note</th>', html)
            self.assertNotIn(">Result</th>", html)
            self.assertIn("<td>&lt;A&gt;</td>", html)
            self.assertNotIn("<time", html)
            self.assertNotIn("16:38:00", html)

    def test_platform_dictionary(self):
        path = self.manifest.with_name("platform_manifest.csv")
        path.write_text("platform,model,Protocol,Kit,Cat. No.\nqubit,Qubit 4,NA,old,0012\n")
        catalog = path.with_name("platform.csv")
        catalog.write_text("platform,Cat. No.,kit,application,sub_application\n"
                           "TS,0012,Other,DNA,HS\nQubit,0012,Test kit,RNA,BR\n")
        active = {"qubit": [1], "nanodrop": [], "tapestation": []}
        self.assertEqual(platform_details(path, active)[0]["info"],
                         dict(kit="Test kit", application="RNA", sub_application="BR",
                              catalog="0012", protocol="NA", supplier="NA"))
        with catalog.open("a") as stream:
            stream.write("qubit,0012,Duplicate,RNA,BR\n")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            platform_details(path, active)

    def test_summary_display_id(self):
        self.assertTrue(matches_project("26-M01-0010", "M010010"))
        self.assertFalse(matches_project("26-M01-0011", "M010010"))
        self.assertFalse(matches_project("26-M01-0010", "26M010010"))

    def test_header_and_platform_table(self):
        self.manifest.write_text(self.header + self.entry)
        data = load_report("M1", manifest=self.manifest)
        data["summary"][0] = ("관리번호", "26-M01-0010")
        html = render_html(data)
        self.assertIn('<div class="project-number">26-M01-0010</div>', html)
        self.assertIn('<div class="version">GARCREPORT_V2_261223</div>', html)
        self.assertLess(html.index("26-M01-0010"), html.index("<h1>"))
        self.assertLess(html.index("Platform Metadata"), html.index("Sample Data Table"))
        table = html.split("Platform Metadata", 1)[1].split("</table>", 1)[0]
        rows = table.split("<tr>")[1:]
        self.assertEqual([r.count("<th>") + r.count("<td") for r in rows], [4, 6])
        self.assertEqual(rows[0].count('colspan="2"'), 2)
        for label in ("Platform", "Protocol name", "Kit", "Cat. No.", "Supplier"):
            self.assertIn(f"<th>{label}</th>", table)
