"""Exercise the shared trace contract for rules and source-backed facts."""

from dataclasses import replace
from unittest import TestCase

from step import DerivationState, Designation, ElementRef, Varna, VarnaGroup
from sutra import SourceSutra
from sutras import SUTRAS
from sutras.adhyaya_01.pada_03.sutra_002 import UpadesheAjanunasikaIt


class SutraTest(TestCase):
    def test_rule_returns_a_contextual_step_or_no_application(self) -> None:
        s, u, aa, outside, plain, taught_group, other_group = map(ElementRef, range(7))
        state = DerivationState(
            (
                Varna(s, "स्", nasalized=True),
                Varna(u, "उ", nasalized=True),
                Varna(aa, "आ", nasalized=True),
                Varna(outside, "उ", nasalized=True),
                Varna(plain, "इ"),
            ),
            groups=(
                VarnaGroup(taught_group, (s, u, aa, plain), "सुँआँइ"),
                VarnaGroup(other_group, (outside,), "उँ"),
            ),
            designations=(Designation(taught_group, "उपदेश", "0.0.0"),),
        )
        rule = SUTRAS["1.3.2"]
        self.assertIsInstance(rule, UpadesheAjanunasikaIt)
        self.assertEqual((rule.chapter, rule.quarter, rule.number), (1, 3, 2))
        self.assertEqual(rule.text, "उपदेशेऽजनुनासिक इत्")

        self.assertEqual(rule.apply(replace(state, designations=())), ())
        hidden_u = replace(
            state,
            varnas=(
                state.varnas[0],
                replace(state.varnas[1], lupta=True),
                *state.varnas[2:],
            ),
        )
        self.assertEqual([step.targets for step in rule.apply(hidden_u)], [(aa,)])
        steps = rule.apply(state)
        self.assertEqual([step.targets for step in steps], [(u,), (aa,)])
        for step, sound in zip(steps, ("उँ", "आँ"), strict=True):
            self.assertEqual(step.sutra, "1.3.2")
            self.assertIs(step.before, state)
            self.assertIn("उपदेश सुँआँइ", step.reason)
            self.assertIn(sound, step.reason)
            self.assertNotIn(
                step.targets,
                [candidate.targets for candidate in rule.apply(step.after)],
            )
            self.assertEqual(step.after.visible_varnas(), state.visible_varnas())
            (target,) = step.targets
            self.assertEqual(
                step.after.designations_for(target),
                (Designation(target, "इत्", "1.3.2"),),
            )
            self.assertEqual(step.after.designations_for(outside), ())

    def test_source_fact_requires_explicit_recording(self) -> None:
        s, u, group = map(ElementRef, range(3))
        before = DerivationState(())
        after = DerivationState(
            (Varna(s, "स्"), Varna(u, "उ", nasalized=True)),
            (VarnaGroup(group, (s, u), "सुँ"),),
        )
        source = SourceSutra("Introduce सुँ in its taught form.", "सिद्धान्तकौमुदी")
        step = source.record(before, after, (group,))

        self.assertEqual(source.apply(before), ())
        self.assertEqual(step.sutra, "0.0.0")
        self.assertEqual(step.targets, (group,))
        self.assertIn("सिद्धान्तकौमुदी", step.reason)
