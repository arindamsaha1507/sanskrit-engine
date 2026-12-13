"""Shared target discovery and single-वर्ण assignments for the इत् rules."""

from abc import abstractmethod
from collections.abc import Iterator
from dataclasses import replace

from step import DerivationState, Designation, ElementRef, Step, Varna, VarnaGroup
from sutra import Sutra


def upadesha_groups(state: DerivationState, *required: str) -> tuple[VarnaGroup, ...]:
    """Find taught groups that directly bear all the required designations."""
    return tuple(
        group
        for group in state.groups
        if {"उपदेश", *required}
        <= {fact.name for fact in state.designations_for(group.ref)}
    )


def upadesha_edges(
    state: DerivationState, position: int, *required: str
) -> Iterator[tuple[VarnaGroup, Varna]]:
    """Read the first or last occurrence in the taught group."""
    varnas = {varna.ref: varna for varna in state.varnas}
    for group in upadesha_groups(state, *required):
        # A hidden member still defines the original boundary.
        if group.members and (varna := varnas.get(group.members[position])) is not None:
            yield group, varna


def unmarked_visible_refs(state: DerivationState) -> set[ElementRef]:
    marked = {fact.bearer for fact in state.designations if fact.name == "इत्"}
    return {varna.ref for varna in state.visible_varnas()} - marked


def mark_it_group(
    state: DerivationState, targets: tuple[ElementRef, ...], marker: str, rule: str
) -> DerivationState:
    """Add a subgroup and assign इत् to that group as one unit."""
    last_ref = max(
        [group.ref.id for group in state.groups]
        + [varna.ref.id for varna in state.varnas]
    )
    group = VarnaGroup(ElementRef(last_ref + 1), targets, marker)
    fact = Designation(group.ref, "इत्", rule)
    return replace(
        state,
        groups=state.groups + (group,),
        designations=state.designations + (fact,),
    )


class SingleVarnaItSutra(Sutra):
    """Record इत् on one visible, previously unmarked वर्ण."""

    @abstractmethod
    def candidates(self, state: DerivationState) -> Iterator[tuple[VarnaGroup, Varna]]:
        """Find the taught context and वर्ण that satisfy this rule's conditions."""

    def propose(self, state: DerivationState) -> tuple[Step, ...]:
        return tuple(
            self.record(state, self._mark(state, ref), (ref,))
            for ref in self.matches(state)
        )

    def blocked_refs(self, state: DerivationState) -> set[ElementRef]:
        return set()

    def matches(
        self, state: DerivationState
    ) -> dict[ElementRef, tuple[VarnaGroup, Varna]]:
        available = unmarked_visible_refs(state)
        matches: dict[ElementRef, tuple[VarnaGroup, Varna]] = {}
        for group, varna in self.candidates(state):
            if varna.ref in available:
                matches.setdefault(varna.ref, (group, varna))
        return matches

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        blocked = self.blocked_refs(state)
        return tuple((ref,) for ref in self.matches(state) if ref not in blocked)

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return self._mark(state, targets[0])

    def _mark(self, state: DerivationState, ref: ElementRef) -> DerivationState:
        fact = Designation(ref, "इत्", self.sutra_id)
        return replace(state, designations=state.designations + (fact,))


class EdgeItSutra(SingleVarnaItSutra):
    """Assign इत् to one वर्ण at an original taught boundary."""

    initial = True
    required_designations: tuple[str, ...] = ("प्रत्यय",)

    def candidates(self, state: DerivationState) -> Iterator[tuple[VarnaGroup, Varna]]:
        position = 0 if self.initial else -1
        for group, varna in upadesha_edges(
            state, position, *self.required_designations
        ):
            if self.accepts(state, group, varna):
                yield group, varna

    @abstractmethod
    def accepts(self, state: DerivationState, group: VarnaGroup, varna: Varna) -> bool:
        """Check the rule-specific conditions on a boundary वर्ण."""

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        group, varna = self.matches(before)[targets[0]]
        position = "initial" if self.initial else "final"
        upadesha = (
            group.dhatu_adesha.aupadeshika
            if group.dhatu_adesha is not None
            else group.original_form
        )
        return f"The {position} {varna.sound} in उपदेश {upadesha} receives इत्."
