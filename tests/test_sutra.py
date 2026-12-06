"""Exercise the shared trace contract for rules and source-backed facts."""

from dataclasses import replace
from unittest import TestCase

from step import DerivationState, Designation, ElementRef, Varna, VarnaGroup
from sutra import SourceSutra, Sutra


class MarkExample(Sutra):
    """A test rule with an explanation that depends on the targeted sound."""

    chapter, quarter, number = 1, 3, 2
    text = "उपदेशेऽजनुनासिक इत्"

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        for varna in state.varnas:
            if targets == (varna.ref,) and varna.nasalized:
                fact = Designation(varna.ref, "इत्", self.sutra_id)
                return replace(state, designations=state.designations + (fact,))
        return None

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        sound = next(varna.sound for varna in before.varnas if varna.ref in targets)
        return f"The nasalized {sound} receives इत्."


class SutraTest(TestCase):
    def test_rule_returns_a_contextual_step_or_no_application(self) -> None:
        s, u = ElementRef(0), ElementRef(1)
        state = DerivationState((Varna(s, "स्"), Varna(u, "उ", nasalized=True)))
        rule = MarkExample()

        self.assertIsNone(rule.apply(state, (s,)))
        step = rule.apply(state, (u,))
        assert step is not None
        self.assertEqual(step.sutra, "1.3.2")
        self.assertEqual(step.targets, (u,))
        self.assertEqual(step.reason, "The nasalized उ receives इत्.")
        self.assertEqual(step.after.visible_varnas(), step.before.visible_varnas())

    def test_source_fact_requires_explicit_recording(self) -> None:
        s, u, group = map(ElementRef, range(3))
        before = DerivationState(())
        after = DerivationState(
            (Varna(s, "स्"), Varna(u, "उ", nasalized=True)),
            (VarnaGroup(group, (s, u), "सुँ"),),
        )
        source = SourceSutra("Introduce सुँ in its taught form.", "सिद्धान्तकौमुदी")
        step = source.record(before, after, (group,))

        self.assertIsNone(source.apply(before, (group,)))
        self.assertEqual(step.sutra, "0.0.0")
        self.assertEqual(step.targets, (group,))
        self.assertIn("सिद्धान्तकौमुदी", step.reason)
