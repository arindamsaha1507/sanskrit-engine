"""Forward णत्व in marked padas and the तुमुन् pipeline."""

from unittest import TestCase

from derivation_options import tumun_rules
from dhatupatha import find_dhatus
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState
from sutras import SUTRAS
from tests.test_tripadi_consonants import pada


class NatvaTest(TestCase):
    def test_r_varna_varttika_is_cited_for_both_natva_rules(self):
        for form, expected, rule in (
            ("तिसृनाम्", "तिसृणाम्", "8.4.1"),
            ("पितॄनाम्", "पितॄणाम्", "8.4.1"),
            ("कृपेन", "कृपेण", "8.4.2"),
            ("करनाम", "करणाम", "8.4.2"),
        ):
            with self.subTest(form=form):
                result = derive(pada(form), [SUTRAS["8.4.1"], SUTRAS["8.4.2"]])
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)
                (step,) = result.steps
                self.assertEqual(step.sutra, rule)
                self.assertEqual(
                    [detail.sutra for detail in step.rule_explanations],
                    [] if form == "करनाम" else ["varttika.r-varna-natva"],
                )

    def test_tumun_retroflexes_the_num_but_requires_a_trigger(self):
        for index, expected in (
            ("01.0679", "रिण्वितुम्"),
            ("01.0680", "रण्वितुम्"),
            ("01.0678", "जिन्वितुम्"),
        ):
            with self.subTest(index=index):
                state = DerivationState.from_forms(find_dhatus(index)[0])
                result = derive(state, tumun_rules())
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)
                steps = [s for s in result.steps if s.sutra == "8.4.2"]
                self.assertEqual(bool(steps), index != "01.0678")
                if steps:
                    self.assertIn("अट्", steps[0].reason)

    def test_direct_and_intervening_rules_and_pada_boundaries(self):
        for form, rule, expected in (
            ("कर्ण", None, "कर्ण"),
            ("कर्न", "8.4.1", "कर्ण"),
            ("हरन", "8.4.2", "हरण"),
            ("अर्केन", "8.4.2", "अर्केण"),
            ("तृंहन", "8.4.2", "तृंहण"),
            ("अर्चन", None, "अर्चन"),
            ("अर्केन्", None, "अर्केन्"),
        ):
            with self.subTest(form=form):
                result = derive(pada(form), [SUTRAS["8.4.1"], SUTRAS["8.4.2"]])
                self.assertEqual(
                    [s.sutra for s in result.steps], [rule] if rule else []
                )
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)
        self.assertFalse(derive(pada("र", "न"), [SUTRAS["8.4.2"]]).steps)
