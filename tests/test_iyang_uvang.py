"""6.4.77 at an aṅga–pratyaya junction."""

from unittest import TestCase

from derivation_options import tumun_rules
from dhatupatha import find_dhatus
from pratipadika import Pratipadika
from pratyaya import Pratyaya
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState
from sutras import SUTRAS


class IyangUvangTest(TestCase):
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
