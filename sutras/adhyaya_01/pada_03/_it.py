"""Shared उपदेश boundary matching for the इत् rules in this pāda."""

from abc import abstractmethod
from dataclasses import replace

from step import DerivationState, Designation, ElementRef, Varna, VarnaGroup
from sutra import Sutra


def upadesha_groups(state: DerivationState, *required: str) -> tuple[VarnaGroup, ...]:
    """Find taught groups that directly bear all the required designations."""
    return tuple(
        group
        for group in state.groups
        if {"उपदेश", *required}
        <= {fact.name for fact in state.designations_for(group.ref)}
    )


class EdgeItSutra(Sutra):
    """Assign इत् to one वर्ण at an original taught boundary."""

    initial = True
    required_designations: tuple[str, ...] = ("प्रत्यय",)

    def matches(
        self, state: DerivationState
    ) -> dict[ElementRef, tuple[VarnaGroup, Varna]]:
        visible = {varna.ref: varna for varna in state.visible_varnas()}
        marked = {fact.bearer for fact in state.designations if fact.name == "इत्"}
        matches: dict[ElementRef, tuple[VarnaGroup, Varna]] = {}
        for group in upadesha_groups(state, *self.required_designations):
            if not group.members:
                continue
            # Use the taught boundary, even after another member undergoes लोप.
            ref = group.members[0 if self.initial else -1]
            varna = visible.get(ref)
            if (
                varna is not None
                and ref not in marked
                and self.accepts(state, group, varna)
            ):
                matches.setdefault(ref, (group, varna))
        return matches

    @abstractmethod
    def accepts(self, state: DerivationState, group: VarnaGroup, varna: Varna) -> bool:
        """Check the rule-specific conditions on a boundary वर्ण."""

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        return tuple((ref,) for ref in self.matches(state))

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if len(targets) != 1 or targets[0] not in self.matches(state):
            return None
        fact = Designation(targets[0], "इत्", self.sutra_id)
        return replace(state, designations=state.designations + (fact,))

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        group, varna = self.matches(before)[targets[0]]
        position = "initial" if self.initial else "final"
        return (
            f"The {position} {varna.sound} in उपदेश {group.original_form} receives इत्."
        )
