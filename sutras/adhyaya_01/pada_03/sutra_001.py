"""1.3.1 भूवादयो धातवः.

See https://ashtadhyayi.com/sutraani/1/3/1.
"""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef
from sutra import Sutra


class BhuvadayoDhatavah(Sutra):
    """Assign धातु to a group introduced with a selected Dhātupāṭha sense."""

    chapter, quarter, number = 1, 3, 1
    text = "भूवादयो धातवः"

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        already_designated = {
            fact.bearer for fact in state.designations if fact.name == "धातु"
        }
        return tuple(
            (group.ref,)
            for group in state.groups
            if group.dhatupatha_entry is not None
            and group.ref not in already_designated
        )

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        (target,) = targets
        designation = Designation(target, "धातु", self.sutra_id)
        return replace(state, designations=state.designations + (designation,))

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        (target,) = targets
        entry = next(
            group.dhatupatha_entry
            for group in before.groups
            if group.ref == target and group.dhatupatha_entry is not None
        )
        return (
            f"Dhātupāṭha {entry.base_index} lists {entry.aupadeshika} in the sense "
            f"{entry.artha} (gaṇa {entry.gana}), so this group receives धातु-संज्ञा."
        )
