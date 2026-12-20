"""Independent references, audit outcomes and registry-driven page controls."""

import csv
import io
from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

from audit_page import audit_csv
from audit_registry import (
    AUDITS,
    AuditDefinition,
    DerivedForm,
    run_audit,
    tumun_references,
)
from dhatupatha import find_dhatus, load_dhatupatha, original_dhatu_reference


class AuditRegistryTest(TestCase):
    def test_reference_tumun_outcomes_and_csv(self) -> None:
        entries = [find_dhatus(index)[0] for index in ("08.0010", "01.0001", "10.0001")]
        result = run_audit("tumun", entries)
        self.assertEqual(
            [row.status for row in result.rows],
            ["Matching", "Matching", "Matching"],
        )
        self.assertEqual(result.rows[0].actual, "कर्तुम्")
        self.assertEqual(result.rows[1].expected, ("भवितुम्",))
        self.assertEqual(result.rows[2].expected, ("चोरयितुम्",))
        self.assertEqual(result.rows[1].actual, "भवितुम्")
        self.assertEqual(result.rows[2].actual, "चोरयितुम्")
        self.assertEqual(result.checked, 3)
        records = list(csv.DictReader(io.StringIO(audit_csv(result))))
        self.assertEqual(records[1]["Expected"], "भवितुम्")
        self.assertIn("3.3.10", records[1]["Rules applied"])
        self.assertEqual(len(tumun_references()), 2227)
        self.assertEqual(tumun_references()["01.0023"], ("गूर्दितुम्",))

    def test_yat_audit_compares_stems_and_omits_bare_roots(self) -> None:
        bhū, kṛ = (find_dhatus(index)[0] for index in ("01.0001", "08.0010"))
        match, no_reference = run_audit("yat", (bhū, kṛ)).rows
        self.assertEqual(
            (match.status, match.expected, match.actual), ("Matching", ("भव्य",), "भव्य")
        )
        self.assertIn("6.1.80", match.rules)
        self.assertEqual(
            (no_reference.status, no_reference.actual), ("No reference", "")
        )

    def test_kshiv_uses_the_short_vowel_in_both_audits(self) -> None:
        entry = find_dhatus("01.0648")[0]
        self.assertEqual(entry.aupadeshika, "क्षिवुँ")
        self.assertEqual(original_dhatu_reference(entry).aupadeshika, "क्षिवुँ")
        for audit_id, form in (("dhatu", "क्षिव्"), ("tumun", "क्षेवितुम्")):
            with self.subTest(audit_id=audit_id):
                row = run_audit(audit_id, [entry]).rows[0]
                self.assertEqual((row.actual, row.status), (form, "Matching"))

    def test_sukshya_entries_follow_their_published_tumun_forms(self) -> None:
        for index, upadesha, form in (
            ("01.1048", "षूक्ष्यँ", "सूक्ष्यितुम्"),
            ("01.0586", "सूर्क्ष्यँ", "सूर्क्ष्यितुम्"),
        ):
            with self.subTest(index=index):
                entry = find_dhatus(index)[0]
                self.assertEqual(entry.aupadeshika, upadesha)
                row = run_audit("tumun", [entry]).rows[0]
                self.assertEqual((row.actual, row.status), (form, "Matching"))

    def test_it_metadata_distinguishes_nearby_dhatupatha_entries(self) -> None:
        for index, settva, accent, expected in (
            ("03.0021", "S", "उदात्तोपदेशः", "केतितुम्"),
            ("03.0020", "A", "अनुदात्तोपदेशः", "केतुम्"),
            ("04.0121", "S", "उदात्तोपदेशः", "पोषितुम्"),
            ("04.0079", "A", "अनुदात्तोपदेशः", "पोष्टुम्"),
            ("04.0127", "S", "उदात्तोपदेशः", "स्वेदितुम्"),
            ("04.0085", "A", "अनुदात्तोपदेशः", "स्वेत्तुम्"),
        ):
            with self.subTest(index=index):
                entry = find_dhatus(index)[0]
                self.assertEqual(entry.settva, settva)
                self.assertIn(accent, entry.tags)
                (row,) = run_audit("tumun", [entry]).rows
                self.assertEqual((row.actual, row.status), (expected, "Matching"))
                self.assertEqual("7.2.35" in row.rules, settva == "S")

    def test_rikshi_keeps_final_i_in_both_audits(self) -> None:
        entry = find_dhatus("05.0038")[0]
        self.assertEqual(entry.aupadeshika, "ऋक्षि")
        self.assertEqual(entry.settva, "S")
        self.assertEqual(entry.pronunciation_only, ())
        (root,) = run_audit("dhatu", [entry]).rows
        self.assertEqual((root.actual, root.status), ("ऋक्षि", "Matching"))
        self.assertNotIn("source.pronunciation", root.rules)
        (tumun,) = run_audit("tumun", [entry]).rows
        self.assertEqual((tumun.actual, tumun.status), ("ऋक्षयितुम्", "Matching"))
        self.assertLess(tumun.rules.index("7.2.35"), tumun.rules.index("7.3.84"))
        self.assertLess(tumun.rules.index("7.3.84"), tumun.rules.index("6.1.78"))

    def test_ranga_gatau_follows_the_accented_dhatupatha(self) -> None:
        entry = find_dhatus("10.0397")[0]
        self.assertEqual(original_dhatu_reference(entry).aupadeshika, "रङ्गँ")
        (row,) = run_audit("tumun", [entry]).rows
        self.assertEqual((row.actual, row.status), ("रङ्गयितुम्", "Matching"))

    def test_required_upasargas_are_part_of_the_tumun_derivation(self) -> None:
        for index, prefix, form in (
            ("02.0012", "आङ्", "आशासितुम्"),
            ("02.0041", "अधि", "अध्येतुम्"),
            ("02.0042", "अधि", "अध्येतुम्"),
            ("02.0070", None, "शासितुम्"),
            ("10.0368", "आङ्", "आसादयितुम्"),
        ):
            with self.subTest(index=index):
                entry = find_dhatus(index)[0]
                self.assertEqual(entry.required_upasarga, prefix)
                (row,) = run_audit("tumun", [entry]).rows
                self.assertEqual((row.actual, row.status), (form, "Matching"))
                if prefix == "अधि":
                    self.assertLess(
                        row.rules.index("7.3.84"), row.rules.index("6.1.77")
                    )
                if prefix is not None:
                    self.assertIn(prefix, row.reference_note)

    def test_alternatives_missing_references_unresolved_and_errors(self) -> None:
        root = find_dhatus("08.0010")[0]
        definition = AuditDefinition(
            "Example",
            "Test registry extension",
            "https://example.org",
            lambda: {root.base_index: ("other", "कर्तुम्")},
            lambda entry: DerivedForm("कर्तुम्", (), "settled"),
        )
        with patch.dict(AUDITS, {"example": definition}):
            self.assertEqual(run_audit("example", [root]).count("Matching"), 1)
            AUDITS["example"] = replace(definition, references=lambda: {})
            self.assertEqual(run_audit("example", [root]).count("No reference"), 1)
            AUDITS["example"] = replace(
                definition, derive=lambda entry: DerivedForm("कर्तुम्", (), "unresolved")
            )
            self.assertEqual(run_audit("example", [root]).count("Unresolved"), 1)

            def fail(entry):
                raise ValueError("unsupported case")

            AUDITS["example"] = replace(definition, derive=fail)
            result = run_audit("example", [root])
            self.assertEqual(result.count("Error"), 1)
            self.assertIn("unsupported case", result.rows[0].error)

    def test_ghatadi_cross_references_have_no_independent_tumun_forms(self) -> None:
        references = tumun_references()
        for index, linked_indices in (
            ("01.0922", ("01.1067", "02.0048")),
            ("01.0923", ("09.0043", "10.0118")),
        ):
            with self.subTest(index=index):
                row = run_audit("tumun", find_dhatus(index)).rows[0]
                self.assertNotIn(index, references)
                self.assertEqual(row.status, "No reference")
                for linked_index in linked_indices:
                    self.assertIn(linked_index, references)
                    self.assertIn(linked_index, row.reference_note)

    def test_ganasutras_are_excluded_without_deriving(self) -> None:
        entry = next(root for root in load_dhatupatha() if "ganasutra" in root.tags)
        result = run_audit("tumun", [entry])
        self.assertEqual(result.checked, 0)
        self.assertEqual(result.count("Excluded"), 1)

    def test_page_runs_only_selected_audit_and_retains_results(self) -> None:
        from streamlit.testing.v1 import AppTest
        from streamlit.testing.v1.element_tree import Element

        result = run_audit("tumun", [find_dhatus(i)[0] for i in ("08.0010", "04.0062")])
        matching, nah = result.rows
        mismatch = replace(nah, actual="नढुम्", status="Mismatching")
        result = replace(result, rows=(matching, mismatch))
        app = AppTest.from_file("../app.py").run(timeout=60)
        app.switch_page("app_pages/audit.py").run()
        app.selectbox[0].select("tumun").run()
        with patch("audit_page.run_audit", return_value=result) as run:
            app.button[0].click().run()
            run.assert_called_once_with("tumun")
        self.assertFalse(app.exception)
        self.assertEqual(app.dataframe[0].value.iloc[0]["Dhātu"], "नह्")
        overview = next(
            item.value
            for item in app.get("html")
            if isinstance(item, Element)
            and item.value.startswith('<div class="sv-audit-overview">')
        )
        self.assertEqual(overview.count('title="'), len(result.rows))
        self.assertIn('title="04.0062 · नह् · Mismatching"', overview)
        self.assertIn('title="08.0010 · कृ · Matching"', overview)
        app.multiselect[0].set_value(["Matching"]).run()
        self.assertEqual(app.dataframe[0].value.iloc[0]["Derived"], "कर्तुम्")
        self.assertTrue(
            any(
                isinstance(item, Element) and item.value == overview
                for item in app.get("html")
            )
        )
        app.selectbox[0].select("dhatu").run()
        self.assertFalse(app.metric)
        app.selectbox[0].select("tumun").run()
        self.assertTrue(app.metric)
        self.assertFalse(app.exception)

    def test_page_recomputes_a_saved_audit_after_source_data_changes(self) -> None:
        from pathlib import Path
        from tempfile import TemporaryDirectory

        from streamlit.testing.v1 import AppTest

        current = find_dhatus("01.1048")[0]
        previous = replace(current, dhatu="सूर्क्ष्य्", aupadeshika="षूर्क्ष्यँ")
        app = AppTest.from_file("../app.py").run(timeout=60)
        app.switch_page("app_pages/audit.py").run()
        app.selectbox[0].select("tumun").run()
        with TemporaryDirectory() as directory:
            data_path = Path(directory) / "dhatupatha.json"
            data_path.write_text("original snapshot", encoding="utf-8")
            with (
                patch("audit_page.DATA_PATH", data_path),
                patch(
                    "audit_page.run_audit",
                    side_effect=[
                        run_audit("tumun", [previous]),
                        run_audit("tumun", [current]),
                    ],
                ) as run,
            ):
                app.button[0].click().run()
                self.assertEqual(app.dataframe[0].value.iloc[0]["Derived"], "सूर्क्ष्यितुम्")
                data_path.write_text("corrected snapshot", encoding="utf-8")
                app.multiselect[0].set_value(["Matching"]).run()
                self.assertEqual(run.call_count, 2)
        self.assertFalse(app.exception)
        row = app.dataframe[0].value.iloc[0]
        self.assertEqual(
            (row["Index"], row["Derived"], row["Status"]),
            ("01.1048", "सूक्ष्यितुम्", "Matching"),
        )
