"""Run the declarative cases and check that unknown precedence halts safely."""

from dataclasses import replace
from unittest import TestCase

from dhatupatha import Dhatu, find_dhatus
from pratyaya import Pratyaya
from resolver import StopReason, derive
from step import DerivationState, Designation, ElementRef, LopaKind
from sutra import Sutra
from sutras import SUTRAS, VARTTIKAS
from tests.derivation_cases import RootInput, Target, load_cases


def _refs(state: DerivationState, target: Target) -> tuple[ElementRef, ...]:
    group = state.groups[target.group]
    if not target.positions:
        return (group.ref,)
    members = tuple(group.members[index] for index in target.positions)
    if target.subgroup:
        (subgroup,) = (
            child
            for child in state.groups
            if child.ref != group.ref and child.members == members
        )
        return (subgroup.ref,)
    return members


class _Rewrite(Sutra):
    """A test operation that reads one occurrence and replaces another."""

    chapter = quarter = number = 0
    text = "Test rewrite"

    def __init__(self, rule: str, target: int, reads: int, new_sound: str) -> None:
        self.rule = rule
        self.target = target
        self.reads = reads
        self.new_sound = new_sound

    @property
    def sutra_id(self) -> str:
        return self.rule

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        target = state.varnas[self.target]
        if state.varnas[self.reads].sound == "अ" and target.sound != self.new_sound:
            return ((target.ref,),)
        return ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        target = replace(state.varnas[self.target], sound=self.new_sound)
        return replace(
            state,
            varnas=(
                *state.varnas[: self.target],
                target,
                *state.varnas[self.target + 1 :],
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return f"Replace the target with {self.new_sound}."


class _TripadiRewrite(_Rewrite):
    chapter, quarter, number = 8, 2, 78


class ResolverTest(TestCase):
    def test_derivation_cases(self) -> None:
        for case in load_cases():
            with self.subTest(case=case.name):
                inputs: list[str | Dhatu | Pratyaya] = []
                for item in case.initial_forms:
                    if isinstance(item, RootInput):
                        (root,) = find_dhatus(item.dhatupatha_index)
                        inputs.append(root)
                    else:
                        inputs.append(item)
                initial = DerivationState.from_forms(*inputs)
                result = derive(initial)
                self.assertEqual(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(len(result.steps), len(case.expected_steps))
                for step, expected in zip(
                    result.steps, case.expected_steps, strict=True
                ):
                    self.assertEqual(
                        (step.sutra, step.targets),
                        (
                            expected.rule,
                            tuple(
                                ref
                                for target in expected.targets
                                for ref in _refs(step.before, target)
                            ),
                        ),
                    )
                    for target in expected.targets:
                        if target.subgroup and step.sutra == "1.3.9":
                            (ref,) = _refs(step.before, target)
                            group = next(g for g in step.after.groups if g.ref == ref)
                            self.assertIs(group.elision, LopaKind.LOPA)
                            self.assertEqual(step.after.visible_varnas(group), ())
                            self.assertEqual(
                                tuple(
                                    v
                                    for v in step.before.varnas
                                    if v.ref in group.members
                                ),
                                tuple(
                                    v
                                    for v in step.after.varnas
                                    if v.ref in group.members
                                ),
                            )
                self.assertEqual(
                    tuple(
                        v.sound + ("ँ" if v.nasalized else "")
                        for v in result.state.visible_varnas()
                    ),
                    case.visible_varnas,
                )
                blocks = set()
                for round_ in result.rounds:
                    for decision in round_.blocks:
                        self.assertIn(decision.candidate, round_.candidates)
                        self.assertIn(decision.blocker, round_.candidates)
                        blocks.add(
                            (
                                decision.blocker.sutra,
                                decision.candidate.sutra,
                                decision.candidate.targets,
                            )
                        )
                self.assertEqual(
                    blocks,
                    {
                        (item.blocker, item.rule, _refs(initial, item.target))
                        for item in case.expected_blocks
                    },
                )

                expected_facts = set()
                for expected in case.expected_steps:
                    if expected.designation is None:
                        continue
                    self.assertEqual(len(expected.targets), 1)
                    refs = _refs(initial, expected.targets[0])
                    if len(refs) == 1:
                        (bearer,) = refs
                    else:
                        (marker,) = (
                            group
                            for group in result.state.groups
                            if group.members == refs
                        )
                        bearer = marker.ref
                    expected_facts.add(
                        Designation(bearer, expected.designation, expected.rule)
                    )
                self.assertEqual(
                    set(result.state.designations) - set(initial.designations),
                    expected_facts,
                )
                self.assertEqual(
                    [step.before for step in result.steps],
                    [initial, *(step.after for step in result.steps[:-1])]
                    if result.steps
                    else [],
                )

    def test_two_independent_group_assignments_can_allocate_in_either_order(
        self,
    ) -> None:
        (pac,) = find_dhatus("01.1151")
        (drsh,) = find_dhatus("01.1143")
        state = DerivationState.from_forms(pac, drsh)
        # The adjacent roots would otherwise assimilate, which is beside the point.
        rules = [
            rule
            for sutra_id, rule in (*SUTRAS.items(), *VARTTIKAS.items())
            if not sutra_id.startswith("8.4.")
        ]
        result = derive(state, rules)
        self.assertEqual(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(
            {group.original_form for group in result.state.groups[len(state.groups) :]},
            {"डु", "इँर्"},
        )

    def test_distinct_targets_can_conflict_when_a_condition_is_overwritten(
        self,
    ) -> None:
        state = DerivationState.from_forms("अअ")
        rules = (_Rewrite("test.a", 0, 0, "इ"), _Rewrite("test.b", 1, 0, "उ"))
        result = derive(state, rules)
        self.assertEqual(result.stop_reason, StopReason.UNRESOLVED)
        self.assertEqual(result.state, state)
        self.assertEqual(result.steps, ())
        (conflict,) = result.rounds[0].conflicts
        self.assertEqual(
            {step.sutra for step in conflict.applications}, {"test.a", "test.b"}
        )

    def test_tripadi_change_cannot_reactivate_an_earlier_rule(self) -> None:
        initial = DerivationState.from_forms("इअ")
        earlier = _Rewrite("6.1.77", 1, 0, "उ")
        later = _TripadiRewrite("8.2.78", 0, 1, "अ")
        rules = (earlier, later)
        result = derive(initial, rules)
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual([step.sutra for step in result.steps], ["8.2.78"])
        self.assertTrue(result.state.tripadi_started)
        self.assertTrue(earlier.propose(result.state))
        self.assertEqual(derive(result.state, rules).steps, ())
        self.assertEqual(
            derive(replace(result.state, tripadi_started=False), rules).steps, ()
        )
