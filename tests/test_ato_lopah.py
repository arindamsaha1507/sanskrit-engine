"""Final short-अ deletion and its introduction-time and स्थानिवत् conditions."""

from dataclasses import replace
from unittest import TestCase

from derivation_options import tumun_rules
from dhatupatha import find_dhatus
from pratyaya import Pratyaya
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState, Designation
from sutras import SUTRAS
from tests.test_guna import attached


def fixture(base, ardhadhatuka=True):
    state = DerivationState.from_forms(base)
    state = state.attach_pratyaya(state.groups[0], Pratyaya("त", "test"))
    return replace(
        state,
        designations=(
            Designation(
                state.groups[-1].ref, "आर्धधातुक" if ardhadhatuka else "सार्वधातुक", "test"
            ),
        ),
    )


class AtoLopahTest(TestCase):
    def test_short_final_a_only_before_ardhadhatuka(self):
        for form, expected in (
            ("कथ", True),
            ("या", False),
            ("चे", False),
            ("कथ्", False),
            ("क३", False),
        ):
            for ardhadhatuka in (True, False):
                with self.subTest(form=form, ardhadhatuka=ardhadhatuka):
                    state = fixture(form, ardhadhatuka)
                    steps = SUTRAS["6.4.48"].apply(state)
                    self.assertEqual(bool(steps), expected and ardhadhatuka)
                    if steps:
                        step = steps[0]
                        self.assertEqual(
                            render_varnas(step.after.visible_varnas()), "कथ्त"
                        )
                        target = step.targets[0]
                        self.assertTrue(
                            next(v for v in step.after.varnas if v.ref == target).lupta
                        )
                        self.assertNotIn(
                            "इत्", [f.name for f in step.after.designations_for(target)]
                        )
                        self.assertFalse(SUTRAS["6.4.48"].apply(step.after))

    def test_a_exposed_or_created_after_introduction_is_not_deleted(self):
        state = fixture("अय्")
        state = replace(
            state,
            varnas=tuple(
                replace(v, lupta=True) if v.ref == state.groups[0].members[-1] else v
                for v in state.varnas
            ),
        )
        self.assertEqual(render_varnas(state.visible_varnas(state.groups[0])), "अ")
        self.assertFalse(SUTRAS["6.4.48"].apply(state))
        state = fixture("इ")
        state = replace(
            state,
            varnas=tuple(
                replace(v, sound="अ") if v.ref == state.groups[0].members[-1] else v
                for v in state.varnas
            ),
        )
        self.assertFalse(SUTRAS["6.4.48"].apply(state))

    def test_lopa_precedes_vriddhi_and_does_not_create_a_new_upadha(self):
        for base, expected in (("अ", "इ"), ("कथ", "कथि"), ("चुर", "चुरि")):
            with self.subTest(base=base):
                result = derive(attached(base))
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)
                self.assertIn("6.4.48", [s.sutra for s in result.steps])
                self.assertFalse(
                    {"7.2.115", "7.2.116", "7.3.86"} & {s.sutra for s in result.steps}
                )

    def test_tumun_and_nested_group_membership(self):
        for root, expected in (("कथ", "कथयितुम्"), ("गण", "गणयितुम्")):
            with self.subTest(root=root):
                result = derive(
                    DerivationState.from_forms(find_dhatus(root)[0]),
                    reversed(tumun_rules()),
                )
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)
                self.assertEqual([s.sutra for s in result.steps].count("6.4.48"), 1)
                self.assertIn("7.3.84", [s.sutra for s in result.steps])
                self.assertEqual(derive(result.state, tumun_rules()).steps, ())
                for group in result.state.groups:
                    if group.components:
                        self.assertEqual(
                            set(group.members),
                            {
                                r
                                for g in result.state.groups
                                if g.ref in group.components
                                for r in g.members
                            },
                        )
