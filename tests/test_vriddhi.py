"""ञ्णित् vṛddhi and explicit अपवाद precedence over guṇa."""

from unittest import TestCase

from pratyaya import Pratyaya
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState
from sutras import SUTRAS
from tests.test_guna import attached


class VriddhiTest(TestCase):
    def test_final_vowels_take_vriddhi_instead_of_guna(self) -> None:
        for base, expected in (
            ("नी", "नाय्"),
            ("भू", "भाव्"),
            ("कृ", "कार्"),
            ("कॄ", "कार्"),
            ("कॢ", "काल्"),
            ("गो", "गाव्"),
            ("अ", "आ"),
        ):
            with self.subTest(base=base):
                result = derive(attached(base))
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                rules = [s.sutra for s in result.steps]
                self.assertIn("7.2.115", rules)
                self.assertNotIn("7.3.84", rules)
                root = result.state.groups[0]
                self.assertEqual(
                    render_varnas(result.state.visible_varnas(root)), expected
                )
                parent = next(g for g in result.state.groups if g.components)
                self.assertEqual(
                    set(parent.members),
                    {
                        r
                        for g in result.state.groups
                        if g.ref in parent.components
                        for r in g.members
                    },
                )
                self.assertEqual(derive(result.state).steps, ())

    def test_both_rules_propose_but_apavada_blocks_guna(self) -> None:
        state = attached("नी")
        preparation = [
            r
            for key, r in SUTRAS.items()
            if key not in {"7.2.115", "7.2.116", "7.3.84", "7.3.86"}
        ]
        state = derive(state, preparation).state
        self.assertTrue(SUTRAS["7.3.84"].apply(state))
        self.assertTrue(SUTRAS["7.2.115"].apply(state))
        for rules in (
            (SUTRAS["7.3.84"], SUTRAS["7.2.115"]),
            (SUTRAS["7.2.115"], SUTRAS["7.3.84"]),
        ):
            result = derive(state, rules)
            self.assertIs(result.stop_reason, StopReason.SETTLED)
            self.assertEqual([s.sutra for s in result.steps], ["7.2.115"])
            self.assertTrue(
                any(
                    d.blocker.sutra == "7.2.115" and d.candidate.sutra == "7.3.84"
                    for round_ in result.rounds
                    for d in round_.blocks
                )
            )

    def test_a_upadha_only_and_ik_upadha_still_gets_guna(self) -> None:
        for base, expected, rule in (
            ("पच्", "पाच्", "7.2.116"),
            ("पठ्", "पाठ्", "7.2.116"),
            ("चुर्", "चोर्", "7.3.86"),
            ("भिद्", "भेद्", "7.3.86"),
        ):
            with self.subTest(base=base):
                result = derive(attached(base))
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertIn(rule, [s.sutra for s in result.steps])
                self.assertEqual(
                    render_varnas(result.state.visible_varnas(result.state.groups[0])),
                    expected,
                )
        result = derive(attached("तक्ष्"))
        self.assertNotIn("7.2.116", [s.sutra for s in result.steps])

    def test_nyit_affix_and_non_dhatu_affix_scope(self) -> None:
        for affix in (
            Pratyaya("घञ्", "3.3.18", taddhita=False),
            Pratyaya("अञ्", "4.1.1", taddhita=True),
        ):
            result = derive(attached("नी", affix))
            self.assertIs(result.stop_reason, StopReason.SETTLED)
            self.assertIn("7.2.115", [s.sutra for s in result.steps])
            self.assertEqual(
                render_varnas(result.state.visible_varnas(result.state.groups[0])),
                "नाय्",
            )
        result = derive(attached("पच्", Pratyaya("तुमुन्", "3.3.10", taddhita=False)))
        self.assertNotIn("7.2.116", [s.sutra for s in result.steps])

    def test_blocking_does_not_lose_guna_on_another_base(self) -> None:
        state = DerivationState.from_forms("नी", "भू")
        first, second = state.groups
        state = state.attach_pratyaya(
            first, Pratyaya("णिच्", "3.1.25", taddhita=False, dhatoh=True)
        )
        state = state.attach_pratyaya(second, Pratyaya("तुमुन्", "3.3.10", taddhita=False))
        result = derive(state)
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        for ref, expected in ((first.ref, "नाय्"), (second.ref, "भव्")):
            group = next(g for g in result.state.groups if g.ref == ref)
            self.assertEqual(
                render_varnas(result.state.visible_varnas(group)), expected
            )
