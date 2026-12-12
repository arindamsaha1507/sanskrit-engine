"""6.4.92 shortens the inner root without reapplying its prior grade."""

from unittest import TestCase

from audit_registry import run_audit
from derivation_options import tumun_rules
from dhatupatha import find_dhatus
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState


class MitamHrasvahTest(TestCase):
    def test_shortening_occurs_in_nijanta_before_tumun_is_introduced(self):
        initial = DerivationState.from_forms(find_dhatus("10.0118")[0])
        result = derive(initial, tumun_rules())
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        (step,) = (s for s in result.steps if s.sutra == "6.4.92")
        before = step.before
        after = step.after
        base = next(g for g in before.groups if g.components)
        suffix = next(g for g in before.groups if g.original_form == "णिच्")
        self.assertEqual(render_varnas(before.visible_varnas(base)), "ज्ञापि")
        self.assertEqual(render_varnas(before.visible_varnas(suffix)), "इ")
        self.assertEqual(render_varnas(after.visible_varnas(base)), "ज्ञपि")
        self.assertEqual(render_varnas(after.visible_varnas(suffix)), "इ")
        introduction = next(s for s in result.steps if s.sutra == "3.3.10")
        self.assertLess(result.steps.index(step), result.steps.index(introduction))
        self.assertEqual(render_varnas(introduction.before.visible_varnas()), "ज्ञपि")
        self.assertEqual(render_varnas(result.state.visible_varnas()), "ज्ञपयितुम्")
        self.assertFalse(derive(result.state, tumun_rules()).steps)
        prepared = derive(initial)
        self.assertEqual(render_varnas(prepared.state.visible_varnas()), "ज्ञपि")

    def test_jnapadi_tumun_matches_including_chi_after_ay_substitution(self):
        roots = [find_dhatus(f"10.{i:04}")[0] for i in range(118, 125)]
        result = run_audit("tumun", roots)
        self.assertEqual(result.count("Matching"), len(roots))
        self.assertEqual(result.rows[-1].actual, "चययितुम्")
