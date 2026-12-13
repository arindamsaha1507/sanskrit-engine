"""7.1.60 नुम् placement and its dependence on the visible affix onset."""

from unittest import TestCase

from audit_registry import run_audit
from derivation_options import tumun_rules
from dhatupatha import find_dhatus
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState


class MasjinashorJhaliTest(TestCase):
    def test_num_placement_and_tumun_audit(self):
        for index, augmented, expected, later_rule in (
            ("06.0151", ("म्", "अ", "स्", "न्", "ज्"), "मङ्क्तुम्", "8.2.29"),
            ("04.0091", ("न्", "अ", "न्", "श्"), "नंष्टुम्", "8.2.36"),
        ):
            with self.subTest(index=index):
                entry = find_dhatus(index)[0]
                (row,) = run_audit("tumun", [entry]).rows
                self.assertEqual((row.actual, row.status), (expected, "Matching"))
                initial = DerivationState.from_forms(entry)
                self.assertNotIn("7.1.60", [s.sutra for s in derive(initial).steps])
                result = derive(initial, tumun_rules())
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                (step,) = [s for s in result.steps if s.sutra == "7.1.60"]
                base = next(g for g in step.after.groups if g.ref == step.targets[0])
                self.assertEqual(
                    tuple(v.sound for v in step.after.visible_varnas(base)), augmented
                )
                self.assertLess(row.rules.index("7.1.60"), row.rules.index(later_rule))
                self.assertFalse(derive(result.state, tumun_rules()).steps)

    def test_num_waits_for_the_it_decision(self):
        initial = DerivationState.from_forms(find_dhatus("04.0091")[0])
        # Allow the इट् branch for this run.
        rules = [rule for rule in tumun_rules() if rule.sutra_id != "7.2.10"]
        result = derive(initial, rules)
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "नशितुम्")
        self.assertNotIn("7.1.60", [s.sutra for s in result.steps])
        (it_round,) = [
            round_
            for round_ in result.rounds
            if round_.selected is not None and round_.selected.sutra == "7.2.35"
        ]
        self.assertIn("7.1.60", [s.sutra for s in it_round.deferred])
