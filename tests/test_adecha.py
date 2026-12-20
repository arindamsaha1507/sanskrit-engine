"""Taught final एच्, अशित् context, and the resulting तुमुन् forms."""

from dataclasses import replace
from unittest import TestCase

from derivation_options import krtya_rules, tumun_rules
from dhatupatha import find_dhatus
from pratyaya import Pratyaya
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState
from sutras import SUTRAS


class AdechaTest(TestCase):
    def test_minaadi_substitution_precedes_tumun(self):
        for index, root_form, expected in (
            ("09.0004", "मी", "मातुम्"),
            ("05.0004", "मि", "मातुम्"),
            ("04.0029", "दी", "दातुम्"),
            ("04.0032", "मी", "मेतुम्"),  # मीङ्
        ):
            with self.subTest(index=index):
                state = DerivationState.from_forms(find_dhatus(index)[0])
                prepared = derive(state)
                self.assertEqual(
                    render_varnas(prepared.state.visible_varnas()), root_form
                )
                result = derive(state, tumun_rules())
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)
                applied = [s.sutra for s in result.steps]
                if index == "04.0032":
                    self.assertNotIn("6.1.50", applied)
                else:
                    self.assertLess(applied.index("6.1.50"), applied.index("3.3.10"))
                    (detail,) = result.steps[applied.index("6.1.50")].rule_explanations
                    self.assertIn("3.3.56 एरच्", detail.reason)
                    self.assertIn("घञ् (3.3.18 भावे) and युक्", detail.reason)

    def test_minaadi_substitution_with_lyap_and_shit(self):
        lyap = Pratyaya("ल्यप्", "7.1.37", vibhakti=False, taddhita=False, dhatoh=True)
        for prefix, index, expected in (
            ("प्र", "09.0004", "प्रमाय"),
            ("नि", "05.0004", "निमाय"),
            ("उप", "04.0029", "उपदाय"),
        ):
            with self.subTest(index=index):
                state = DerivationState.from_forms(prefix, find_dhatus(index)[0])
                result = derive(state.attach_pratyaya(state.groups[1], lyap))
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)
                self.assertIn("6.1.50", [s.sutra for s in result.steps])
        state = DerivationState.from_forms(find_dhatus("09.0004")[0])
        shna = Pratyaya("श्ना", "3.1.83", taddhita=False)
        result = derive(state.attach_pratyaya(state.groups[0], shna))
        self.assertEqual(render_varnas(result.state.visible_varnas()), "मीना")
        self.assertNotIn("6.1.50", [s.sutra for s in result.steps])

    def test_changes_taught_ech_after_marker_lopa(self):
        for index, expected in (
            ("01.1051", "ग्लातुम्"),
            ("04.0040", "शातुम्"),
            ("01.1163", "ह्वातुम्"),
        ):
            with self.subTest(index=index):
                state = DerivationState.from_forms(find_dhatus(index)[0])
                self.assertNotIn("6.1.45", [s.sutra for s in derive(state).steps])
                result = derive(state, tumun_rules())
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertIn("6.1.45", [s.sutra for s in result.steps])
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)

    def test_yat_guna_does_not_restart_the_taught_ech_substitution(self):
        for index, expected in (
            ("01.1051", "ग्लेय"),
            ("04.0040", "शेय"),
            ("01.1163", "ह्वेय"),
        ):
            with self.subTest(index=index):
                state = DerivationState.from_forms(find_dhatus(index)[0])
                rules = krtya_rules("यत्")
                result = derive(state, rules)
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)
                changes = [
                    s.sutra
                    for s in result.steps
                    if s.sutra in {"6.1.45", "6.4.65", "7.3.84"}
                ]
                self.assertEqual(changes, ["6.1.45", "6.4.65", "7.3.84"])
                self.assertFalse(derive(result.state, rules).steps)

    def test_minaadi_yat_keeps_the_substitute_i_for_guna(self):
        from audit_registry import run_audit

        cases = {"04.0029": "देय", "05.0004": "मेय", "09.0004": "मेय"}
        entries = [find_dhatus(index)[0] for index in cases]
        for row in run_audit("yat", entries).rows:
            with self.subTest(index=row.entry.base_index):
                self.assertEqual(
                    (row.status, row.actual), ("Matching", cases[row.entry.base_index])
                )
                self.assertEqual(
                    [
                        rule
                        for rule in row.rules
                        if rule in {"6.1.50", "6.4.65", "7.3.84"}
                    ],
                    ["6.1.50", "6.4.65", "7.3.84"],
                )
                self.assertLess(row.rules.index("6.1.50"), row.rules.index("3.1.97"))

    def test_shit_exception_and_non_shit_ting(self):
        state = derive(DerivationState.from_forms(find_dhatus("01.1051")[0])).state
        for affix, expected in (
            (Pratyaya("शप्", "3.1.68", taddhita=False, dhatoh=True), "ग्लाय"),
            (Pratyaya("तिप्", "3.4.78"), "ग्लाति"),
        ):
            result = derive(state.attach_pratyaya(state.groups[0], affix))
            self.assertIs(result.stop_reason, StopReason.SETTLED)
            self.assertEqual(render_varnas(result.state.visible_varnas()), expected)

    def test_derived_ech_cannot_trigger_the_rule(self):
        root = find_dhatus("01.0001")[0]
        state = derive(DerivationState.from_forms(root)).state
        state = state.attach_pratyaya(state.groups[0], Pratyaya("अ", "3.2.1"))
        state = derive(
            state,
            [
                rule
                for key, rule in SUTRAS.items()
                if key not in {"6.1.45", "6.1.78", "6.4.77"}
            ],
        ).state
        self.assertEqual(render_varnas(state.visible_varnas()), "भोअ")
        self.assertFalse(SUTRAS["6.1.45"].apply(state))

    def test_later_loss_of_a_taught_consonant_does_not_make_an_ech_root(self):
        root = replace(find_dhatus("01.1051")[0], aupadeshika="ग्लैक्")
        state = DerivationState.from_forms(root)
        # This consonant was lost for another reason, with no इत् designation.
        state = replace(
            state, varnas=(*state.varnas[:-1], replace(state.varnas[-1], lupta=True))
        )
        state = state.attach_pratyaya(state.groups[0], Pratyaya("अ", "3.2.1"))
        rules = [SUTRAS[key] for key in ("1.3.1", "3.1.1", "1.3.9", "6.1.45")]
        self.assertNotIn("6.1.45", [s.sutra for s in derive(state, rules).steps])
