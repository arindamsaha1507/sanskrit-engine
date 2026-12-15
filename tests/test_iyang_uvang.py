"""6.4.77 at an aṅga–pratyaya junction."""

from unittest import TestCase

from audit_registry import run_audit
from derivation_options import krtya_rules, tumun_rules
from dhatupatha import find_dhatus
from pratipadika import Pratipadika
from pratyaya import Pratyaya
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState, Designation
from sutras import SUTRAS


class IyangUvangTest(TestCase):
    def test_didhi_and_vevi_tumun_elide_final_i_before_the_it_augment(self):
        for index, expected in (("02.0071", "दीधितुम्"), ("02.0072", "वेवितुम्")):
            with self.subTest(index=index):
                root = find_dhatus(index)[0]
                (row,) = run_audit("tumun", [root]).rows
                self.assertEqual((row.actual, row.status), (expected, "Matching"))
                result = derive(DerivationState.from_forms(root), tumun_rules())
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                it, lopa = result.steps[-2:]
                self.assertEqual((it.sutra, lopa.sutra), ("7.2.35", "7.4.53"))
                self.assertIn(
                    Designation(lopa.targets[0], "लोप", "7.4.53"),
                    result.state.designations,
                )
                self.assertTrue(
                    any(
                        (b.blocker.sutra, b.candidate.sutra) == ("7.4.53", "6.4.77")
                        for round_ in result.rounds
                        for b in round_.blocks
                    )
                )

    def test_didhi_and_vevi_take_yan_before_aniiyar(self):
        for index, expected in (("02.0071", "दीध्यनीय"), ("02.0072", "वेव्यनीय")):
            with self.subTest(index=index):
                entry = find_dhatus(index)[0]
                (row,) = run_audit("aniiyar", [entry]).rows
                self.assertEqual((row.actual, row.status), (expected, "Matching"))
                result = derive(DerivationState.from_forms(entry), krtya_rules("अनीयर्"))
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(result.steps[-1].sutra, "6.4.82")
                blocks = {
                    (decision.blocker.sutra, decision.candidate.sutra)
                    for round_ in result.rounds
                    for decision in round_.blocks
                }
                self.assertIn(("1.1.6", "7.3.84"), blocks)
                self.assertIn(("6.4.82", "6.4.77"), blocks)
                self.assertNotIn("7.4.53", row.rules)

    def test_didhi_final_lopa_is_limited_to_ya_and_i_vowels(self):
        initial = DerivationState.from_forms(find_dhatus("02.0071")[0])
        for spelling, elides in (("यत्", True), ("ई", True), ("अ", False)):
            with self.subTest(affix=spelling):
                affix = Pratyaya(spelling, "3.1.97", vibhakti=False, taddhita=False)
                result = derive(initial.attach_pratyaya(initial.groups[0], affix))
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual("7.4.53" in [s.sutra for s in result.steps], elides)

    def test_didhi_final_lopa_preserves_uvang_at_a_separate_junction(self):
        initial = DerivationState.from_forms(
            find_dhatus("02.0071")[0], find_dhatus("03.0001")[0]
        )
        didhi, hu = initial.groups
        state = initial.attach_pratyaya(
            didhi, Pratyaya("इ", "3.3.1", vibhakti=False, taddhita=False)
        )
        state = state.attach_pratyaya(
            hu, Pratyaya("अक्", "3.3.1", vibhakti=False, taddhita=False)
        )
        result = derive(state)
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "दीधिहुव")
        self.assertEqual([s.sutra for s in result.steps][-2:], ["6.4.77", "7.4.53"])

    def test_kit_affix_exposes_iyang_and_ordinary_guna_takes_precedence(self):
        root = find_dhatus("नी")[0]
        for spelling, expected, rule in (
            ("कअ", "निय", "6.4.77"),
            ("अ", "नय", "7.3.84"),
        ):
            with self.subTest(affix=spelling):
                prepared = derive(DerivationState.from_forms(root)).state
                affix = Pratyaya(spelling, "3.2.102", taddhita=False)
                result = derive(prepared.attach_pratyaya(prepared.groups[0], affix))
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)
                applied = [step.sutra for step in result.steps]
                self.assertIn(rule, applied)
                self.assertNotIn("7.3.84" if rule == "6.4.77" else "6.4.77", applied)

    def test_bhru_and_shnu_scope(self):
        affix = Pratyaya("आ", "4.1.2")
        for base, expected in (
            (Pratipadika("भ्रू"), "भ्रुवा"),
            (Pratipadika("वधू"), "वध्वा"),
            (Pratyaya("श्नु", "3.1.73", taddhita=False), "नुवा"),
        ):
            with self.subTest(base=base):
                state = DerivationState.from_forms(base)
                result = derive(state.attach_pratyaya(state.groups[0], affix))
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)
        state = DerivationState.from_forms(Pratipadika("भ्रू"), affix)
        self.assertFalse(SUTRAS["6.4.77"].apply(state))

    def test_tumun_reads_it_augment_and_ngidvat(self):
        root = find_dhatus("06.0132")[0]
        result = derive(DerivationState.from_forms(root), tumun_rules())
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "नुवितुम्")
        applied = [step.sutra for step in result.steps]
        self.assertLess(applied.index("7.2.35"), applied.index("6.4.77"))
        self.assertNotIn("7.3.84", applied)
        self.assertFalse(derive(result.state, tumun_rules()).steps)
