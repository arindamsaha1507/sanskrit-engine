"""Explicit सत्व prohibition and the annotated तुमुन् reference correction."""

import json
from unittest import TestCase

from audit_registry import REFERENCE_PATH, run_audit
from derivation_options import tumun_rules
from dhatupatha import find_dhatus
from resolver import StopReason, derive
from render import render_varnas
from step import DerivationState


class SatvaPratishedhaTest(TestCase):
    def test_trace_displays_the_prohibition_in_each_affected_round(self):
        from streamlit.testing.v1 import AppTest
        from tests.test_app import resolution_panels

        app = AppTest.from_string(
            "from app import show_result\n"
            "from dhatupatha import find_dhatus\n"
            "from step import DerivationState\n"
            "from resolver import derive\n"
            "from derivation_options import tumun_rules\n"
            "root = find_dhatus('01.0114')[0]\n"
            "show_result(root, derive(DerivationState.from_forms(root), tumun_rules()))\n"
        ).run()
        self.assertFalse(app.exception)
        panels = [
            panel
            for panel in resolution_panels(app)
            if "⊣ Blocked by" in panel and "सत्वप्रतिषेधो वक्तव्यः" in panel
        ]
        self.assertGreater(len(panels), 1)
        for text in panels:
            self.assertEqual(
                text.split("<details>")[0].count('href="?sutra=6.1.64"'), 1
            )
            self.assertIn("Nyāsa", text)
            self.assertIn(
                "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/6/6.1.64.htm",
                text,
            )

    def test_exception_is_explained_and_normal_satva_still_applies(self):
        for index, blocked in (("01.0114", True), ("01.0018", False)):
            with self.subTest(index=index):
                result = derive(
                    DerivationState.from_forms(find_dhatus(index)[0]), tumun_rules()
                )
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                decisions = [
                    b
                    for r in result.rounds
                    for b in r.blocks
                    if b.blocker.sutra == "varttika.satva-pratishedha"
                ]
                self.assertEqual(bool(decisions), blocked)
                if blocked:
                    self.assertEqual(
                        render_varnas(result.state.visible_varnas()), "ष्वक्कितुम्"
                    )
                    self.assertEqual(decisions[0].candidate.sutra, "6.1.64")
                    self.assertIn("Nyāsa", decisions[0].explanation.reason)
                else:
                    self.assertIn("6.1.64", [s.sutra for s in result.steps])

    def test_override_retains_provenance_and_is_shown_in_audit(self):
        data = json.loads(REFERENCE_PATH.read_text())
        override = data["overrides"]["01.0114"]
        self.assertEqual(override["upstream_forms"], ["स्वक्कितुम्"])
        self.assertEqual(data["forms"]["01.0114"], override["forms"])
        source = json.loads(
            REFERENCE_PATH.with_name("tumun-reference-overrides.json").read_text()
        )
        self.assertEqual(source, data["overrides"])
        row = run_audit("tumun", [find_dhatus("01.0114")[0]]).rows[0]
        self.assertEqual(row.status, "Matching")
        self.assertIn("स्वक्कितुम्", row.as_record()["Reference note"])
        self.assertIn("6.1.64", row.reference_note)
