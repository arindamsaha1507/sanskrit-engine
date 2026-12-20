"""The lexical यत् additions under 3.1.97 in the Kāśikā."""

from dataclasses import replace
from typing import ClassVar

from step import DerivationState, Designation, ElementRef
from sutras.adhyaya_03.pada_01.sutra_096 import TavyaHeadingAffix
from sutras.adhyaya_07.pada_03.sutra_084 import substitute_vowels


class YatVarttika(TavyaHeadingAffix):
    chapter = quarter = number = 0
    varttika_parent = "3.1.97"
    source_url = "https://ashtadhyayi.com/sutraani/rp424"
    root_indices: ClassVar[frozenset[str]]

    def __init__(self, *, selected: bool = False) -> None:
        super().__init__(affix="यत्" if selected else None)

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        roots = {
            group.ref
            for group in state.groups
            if group.dhatu_adesha is None
            and group.dhatupatha_entry is not None
            and group.dhatupatha_entry.base_index in self.root_indices
        }
        return tuple(
            eligible
            for targets in super().find_targets(state)
            if (eligible := tuple(ref for ref in targets if ref in roots))
        )

    def supporting_rules(self) -> tuple[str, ...]:
        return (*super().supporting_rules(), self.varttika_parent)


class TakishasiYat(YatVarttika):
    """The expanded wording includes जनी from the shorter जन-derived vārttika."""

    text = "तकिशसिचतियतिजनीनामुपसङ्ख्यानम्"
    root_indices = frozenset({"01.0124", "01.0828", "01.1003", "01.0030", "04.0044"})

    @property
    def sutra_id(self) -> str:
        return "varttika.takishasi-yat"

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return (
            "Introduce यत् for the listed consonant-final roots तक्, शस्, चत्, यत् and जन्."
        )


class HanoVaVadhaCha(YatVarttika):
    """Select the optional यत् branch for हन्, with simultaneous वध substitution."""

    text = "हनो वा वध च"
    source_url = "https://avg-sanskrit.org/documents/सूत्र-सूचिः-part-iii/"
    root_indices = frozenset({"02.0002"})

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        prepared = {
            group.ref
            for group in state.groups
            if tuple(v.sound for v in state.visible_varnas(group)) == ("ह्", "अ", "न्")
        }
        return tuple(
            eligible
            for targets in super().find_targets(state)
            if (eligible := tuple(ref for ref in targets if ref in prepared))
        )

    @property
    def sutra_id(self) -> str:
        return "varttika.hano-va-vadha"

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if self.affix is None or targets not in self.find_targets(state):
            return None
        for ref in targets:
            base = next(group for group in state.groups if group.ref == ref)
            first, _, final = state.visible_varnas(base)
            state = substitute_vowels(
                state, (first.ref, final.ref), {"ह्": ("व्",), "न्": ("ध्", "अ")}
            )
            state = replace(
                state,
                designations=(
                    *state.designations,
                    Designation(ref, "आदेश", self.sutra_id),
                ),
            )
        return self._attach(state, targets, self.affix)

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "In the यत् branch, replace हन् with वध and attach यत्. The alternative ण्यत् branch gives घात्य."
