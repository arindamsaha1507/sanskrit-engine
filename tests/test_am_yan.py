"""अम् and यण् in the सृज् and दृश् derivations."""

from dataclasses import replace
from unittest import TestCase

from derivation_options import tumun_rules
from dhatupatha import find_dhatus
from pratyaya import Pratyaya
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState, Designation
from sutras import SUTRAS


class AmYanTest(TestCase):
    def test_tumun_uses_am_then_yan_in_place_of_guna(self):
        for index, expected in (
            ("01.1143", "द्रष्टुम्"),
            ("04.0075", "स्रष्टुम्"),
            ("06.0150", "स्रष्टुम्"),
        ):
            with self.subTest(index=index):
                initial = DerivationState.from_forms(find_dhatus(index)[0])
                result = derive(initial, tumun_rules())
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)
                rules = [step.sutra for step in result.steps]
                self.assertEqual(rules[-4:], ["6.1.58", "6.1.77", "8.2.36", "8.4.41"])
                self.assertTrue(
                    any(
                        decision.blocker.sutra == "6.1.58"
                        and decision.candidate.sutra == "7.3.86"
                        for round_ in result.rounds
                        for decision in round_.blocks
                    )
                )
                self.assertFalse(derive(result.state, tumun_rules()).steps)

    def test_am_requires_a_jhal_initial_non_kit_verbal_affix(self):
        initial = DerivationState.from_forms(find_dhatus("01.1143")[0])
        for affix in (
            Pratyaya("क्त", "3.2.102", taddhita=False),
            Pratyaya("अन", "3.3.115"),
            Pratyaya("भ्याम्", "4.1.2", vibhakti=True),
        ):
            with self.subTest(affix=affix.aupadeshika):
                result = derive(initial.attach_pratyaya(initial.groups[0], affix))
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertNotIn("6.1.58", [step.sutra for step in result.steps])

        rules = [rule for rule in tumun_rules() if rule.sutra_id != "7.2.10"]
        result = derive(initial, rules)
        ids = [step.sutra for step in result.steps]
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertIn("7.2.35", ids)
        self.assertNotIn("6.1.58", ids)

    def test_yan_uses_the_corresponding_semivowel_and_preserves_the_next_vowel(self):
        rule = SUTRAS["6.1.77"]
        for vowel, semivowel in (
            ("इ", "य्"),
            ("ई", "य्"),
            ("उ", "व्"),
            ("ऊ", "व्"),
            ("ऋ", "र्"),
            ("ॠ", "र्"),
            ("ऌ", "ल्"),
            ("ॡ", "ल्"),
        ):
            with self.subTest(vowel=vowel):
                state = DerivationState.from_forms("ऌ", "अ")
                state = replace(
                    state,
                    varnas=(replace(state.varnas[0], sound=vowel), state.varnas[1]),
                )
                (step,) = rule.apply(state)
                self.assertEqual(
                    [v.sound for v in step.after.visible_varnas()], [semivowel, "अ"]
                )
        for forms in (("इ", "ई"), ("ऋ", "ऌ"), ("उ", "क"), ("इ३", "अ")):
            with self.subTest(forms=forms):
                self.assertFalse(rule.apply(DerivationState.from_forms(*forms)))
        state = DerivationState.from_forms("ई", "अ")
        state = replace(
            state, designations=(Designation(state.groups[0].ref, "प्रगृह्य", "test"),)
        )
        self.assertFalse(rule.apply(state))
