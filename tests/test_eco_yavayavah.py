"""एच् substitution before अच् and its place in the derivation chain."""

from dataclasses import replace
from unittest import TestCase

from derivation_options import tumun_rules
from dhatupatha import find_dhatus
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState
from sutras import SUTRAS
from tests.test_guna import attached


class EchoYavayavahTest(TestCase):
    def test_all_four_substitutes_keep_the_following_vowel(self):
        for vowel, expected in (("ए", "अयि"), ("ओ", "अवि"), ("ऐ", "आयि"), ("औ", "आवि")):
            with self.subTest(vowel=vowel):
                initial = DerivationState.from_forms(vowel, "इ")
                result = derive(initial, [SUTRAS["6.1.78"]])
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)
                self.assertEqual(
                    result.state.visible_varnas(result.state.groups[1]),
                    initial.visible_varnas(initial.groups[1]),
                )
                self.assertEqual(len(result.state.groups[0].members), 2)
                self.assertEqual(derive(result.state, [SUTRAS["6.1.78"]]).steps, ())

    def test_no_substitution_without_an_adjacent_visible_vowel(self):
        for form in ("ए", "ओत", "ऐक", "औम्", "इअ", "उइ"):
            with self.subTest(form=form):
                self.assertFalse(
                    SUTRAS["6.1.78"].apply(DerivationState.from_forms(form))
                )
        initial = DerivationState.from_forms("एकि")
        hidden = replace(
            initial,
            varnas=tuple(
                replace(v, lupta=True) if v.sound == "क्" else v for v in initial.varnas
            ),
        )
        self.assertEqual(
            render_varnas(SUTRAS["6.1.78"].apply(hidden)[0].after.visible_varnas()),
            "अयि",
        )

    def test_multiple_junctions_receive_distinct_occurrence_ids(self):
        result = derive(DerivationState.from_forms("एइओउ"), [SUTRAS["6.1.78"]])
        self.assertEqual(render_varnas(result.state.visible_varnas()), "अयिअवु")
        refs = [v.ref for v in result.state.varnas] + [
            g.ref for g in result.state.groups
        ]
        self.assertEqual(len(refs), len(set(refs)))
        self.assertEqual(len(result.steps), 1)

    def test_tumun_results_and_nested_membership(self):
        for index, expected in (
            ("01.0001", "भवितुम्"),
            ("10.0001", "चोरयितुम्"),
            ("08.0010", "कर्तुम्"),
        ):
            with self.subTest(index=index):
                result = derive(
                    DerivationState.from_forms(find_dhatus(index)[0]), tumun_rules()
                )
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)
                rules = [s.sutra for s in result.steps]
                if index == "08.0010":
                    self.assertNotIn("6.1.78", rules)
                else:
                    self.assertLess(rules.index("7.2.35"), rules.index("6.1.78"))
                    self.assertLess(rules.index("7.3.84"), rules.index("6.1.78"))
                for group in result.state.groups:
                    if group.components:
                        self.assertEqual(
                            set(group.members),
                            {
                                ref
                                for child in result.state.groups
                                if child.ref in group.components
                                for ref in child.members
                            },
                        )

    def test_vriddhi_precedes_sandhi_regardless_of_registration_order(self):
        for rules in (tuple(SUTRAS.values()), tuple(reversed(SUTRAS.values()))):
            result = derive(attached("गो"), rules)
            self.assertIs(result.stop_reason, StopReason.SETTLED)
            self.assertEqual(render_varnas(result.state.visible_varnas()), "गावि")
            steps = [s.sutra for s in result.steps]
            self.assertLess(steps.index("7.2.115"), steps.index("6.1.78"))
