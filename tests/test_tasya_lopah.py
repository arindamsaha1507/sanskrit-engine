"""Batch इत्-lopa preserves bearer identity, provenance, and hidden state."""

from dataclasses import replace
from unittest import TestCase

from dhatupatha import find_dhatus
from pratyaya import Pratyaya
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState, LopaKind
from sutras import SUTRAS, VARTTIKAS


class TasyaLopahTest(TestCase):
    def test_one_application_elides_all_markers_across_root_and_affix(self) -> None:
        root = find_dhatus("01.1151")[0]
        initial = DerivationState.from_forms(
            root, Pratyaya("ष्वुन्", "3.1.145", vibhakti=False, taddhita=False)
        )
        marking_rules = [SUTRAS[f"1.3.{number}"] for number in range(1, 9)]
        marked = derive(initial, [*marking_rules, *VARTTIKAS.values()])
        self.assertIs(marked.stop_reason, StopReason.SETTLED)
        state = marked.state
        facts = tuple(f for f in state.designations if f.name == "इत्")
        self.assertEqual(len(facts), 5)
        # Repeated provenance must not duplicate the target or the source list.
        state = replace(state, designations=state.designations + (facts[0],))
        rule = SUTRAS["1.3.9"]
        (step,) = rule.apply(state)
        self.assertEqual(set(step.targets), {f.bearer for f in facts})
        self.assertEqual(len(step.targets), 5)
        self.assertEqual(step.supporting_sutras, ("1.3.2", "1.3.3", "1.3.5", "1.3.6"))
        self.assertEqual(
            step.after.designations,
            tuple(f for f in state.designations if f.name != "उपदेश"),
        )
        self.assertEqual(step.after.attachments, state.attachments)
        self.assertEqual(
            [
                render_varnas(step.after.visible_varnas(g))
                for g in step.after.groups[:2]
            ],
            ["पच्", "वु"],
        )
        subgroup = step.after.groups[-1]
        self.assertIs(subgroup.elision, LopaKind.LOPA)
        self.assertTrue(
            all(not v.lupta for v in step.after.varnas if v.ref in subgroup.members)
        )
        self.assertEqual(rule.apply(step.after), ())
        self.assertIsNone(rule.transform(state, step.targets[:1]))
        self.assertIn("together", step.reason)
        self.assertIn("डु", step.reason)
        self.assertIn("अँ", step.reason)

    def test_full_derivation_has_one_lopa_after_all_assignments(self) -> None:
        initial = DerivationState.from_forms(find_dhatus("01.1151")[0])
        result = derive(initial)
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(
            [step.sutra for step in result.steps],
            ["1.3.1", "1.3.2", "1.3.3", "1.3.5", "1.3.9"],
        )
        self.assertEqual(len(result.steps[-1].targets), 3)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "पच्")
        self.assertTrue(
            any(s.sutra == "1.3.9" for r in result.rounds for s in r.deferred)
        )

    def test_no_marker_still_finishes_upadesha_once(self) -> None:
        initial = DerivationState.from_forms(find_dhatus("01.0001")[0])
        result = derive(initial)
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        steps = [s for s in result.steps if s.sutra == "1.3.9"]
        self.assertEqual(len(steps), 1)
        self.assertEqual(steps[0].targets, ())
        self.assertFalse(any(f.name == "उपदेश" for f in result.state.designations))
        self.assertEqual(SUTRAS["1.3.9"].apply(result.state), ())

    def test_blocked_it_does_not_prevent_completion(self) -> None:
        initial = DerivationState.from_forms(
            Pratyaya("तस्", "3.4.78", vibhakti=True, taddhita=False)
        )
        result = derive(initial)
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "तस्")
        self.assertFalse(any(f.name == "उपदेश" for f in result.state.designations))
        self.assertTrue(any(s.sutra == "1.3.9" and not s.targets for s in result.steps))

    def test_new_affix_has_its_own_upadesha_phase(self) -> None:
        result = derive(DerivationState.from_forms(find_dhatus("10.0001")[0]))
        introduction = next(s for s in result.steps if s.sutra == "3.1.25")
        roots = [g for g in introduction.after.groups if g.dhatupatha_entry]
        self.assertFalse(
            any(
                f.name == "उपदेश"
                for g in roots
                for f in introduction.after.designations_for(g.ref)
            )
        )
        self.assertTrue(any(f.name == "उपदेश" for f in introduction.after.designations))
        self.assertFalse(any(f.name == "उपदेश" for f in result.state.designations))
        self.assertEqual(render_varnas(result.state.visible_varnas()), "चोरि")
