"""7.1.58 इदितो नुम् धातोः.

See https://ashtadhyayi.com/sutraani/7/1/58.
"""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef, Step, Varna, VarnaGroup
from sutra import Sutra
from sutras.adhyaya_01.pada_01.sutra_047 import MidachoNtyatParah


class IditoNumDhatoh(Sutra):
    """Insert नुँम् after the root's last vowel, as 1.1.47 places a मित्."""

    chapter, quarter, number = 7, 1, 58
    text = "इदितो नुम् धातोः"

    def _matches(
        self, state: DerivationState
    ) -> dict[ElementRef, tuple[VarnaGroup, Varna]]:
        varnas = {varna.ref: varna for varna in state.varnas}
        marked = {fact.bearer for fact in state.designations if fact.name == "इत्"}
        inserted = {fact.bearer for fact in state.designations if fact.name == "नुम्"}
        roots = {fact.bearer for fact in state.designations if fact.name == "धातु"}
        matches: dict[ElementRef, tuple[VarnaGroup, Varna]] = {}
        for group in state.groups:
            if (
                group.ref not in roots
                or group.elision is not None
                or inserted.intersection(group.members)
            ):
                continue
            # The इत् must already be elided, so the vowel is the root's last.
            has_idit = any(
                (marker := varnas.get(ref)) is not None
                and marker.sound == "इ"
                and marker.nasalized
                and marker.lupta
                and ref in marked
                for ref in group.members
            )
            vowel = MidachoNtyatParah.anchor(state, group)
            if has_idit and vowel is not None:
                matches[group.ref] = (group, vowel)
        return matches

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        return tuple((ref,) for ref in self._matches(state))

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        match = self._matches(state).get(targets[0]) if len(targets) == 1 else None
        if match is None:
            return None
        group, vowel = match
        new_ref = ElementRef(
            max([g.ref.id for g in state.groups] + [v.ref.id for v in state.varnas]) + 1
        )
        position = next(
            index for index, varna in enumerate(state.varnas) if varna.ref == vowel.ref
        )
        member_position = group.members.index(vowel.ref)
        members = (
            group.members[: member_position + 1]
            + (new_ref,)
            + group.members[member_position + 1 :]
        )
        return replace(
            state,
            varnas=(
                *state.varnas[: position + 1],
                Varna(new_ref, "न्"),
                *state.varnas[position + 1 :],
            ),
            groups=tuple(
                replace(span, members=members) if span.ref == group.ref else span
                for span in state.groups
            ),
            designations=(
                *state.designations,
                Designation(new_ref, "नुम्", self.sutra_id),
            ),
        )

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets), supporting_sutras=("1.1.47",)
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        group, vowel = self._matches(before)[targets[0]]
        return (
            f"{group.original_form} has an इत् इ, so नुँम् is inserted "
            f"after its last vowel {vowel.sound}."
        )
