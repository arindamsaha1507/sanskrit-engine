"""7.1.61 रधिजभोरचि."""

from dataclasses import replace
from typing import ClassVar

from step import (
    BlockedApplication,
    DerivationState,
    ElementRef,
    Step,
    Varna,
    VarnaGroup,
)
from sutra import Sutra
from sutras._augment import insert_after
from sutras.adhyaya_01.pada_01.sutra_047 import MidachoNtyatParah
from sutras.adhyaya_01.pada_03.sutra_002 import VOWELS
from sutras.adhyaya_07.pada_02.sutra_116 import AtaUpadhayah

RADH = "04.0090"
JABH = "01.0453"


class RadhijabhorAchi(Sutra):
    """Insert नुम् in रध् and जभ् before a vowel-initial affix."""

    chapter, quarter, number = 7, 1, 61
    text = "रधिजभोरचि"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/7/7.1.61.htm"
    )

    root_indices: ClassVar[frozenset[str]] = frozenset({RADH, JABH})

    def allows_affix(self, affix: VarnaGroup, names: set[str]) -> bool:
        return "प्रत्यय" in names and "उपदेश" not in names

    def matches(
        self, state: DerivationState
    ) -> tuple[dict[ElementRef, Varna], tuple[ElementRef, ...]]:
        groups = {group.ref: group for group in state.groups}
        visible = state.visible_varnas()
        positions = {varna.ref: i for i, varna in enumerate(visible)}
        inserted = {fact.bearer for fact in state.designations if fact.name == "नुम्"}
        roots = {fact.bearer for fact in state.designations if fact.name == "धातु"}
        matches = {}
        radh_before_it = []
        for link in state.attachments:
            base, affix = groups[link.base], groups[link.affix]
            entry = base.dhatupatha_entry
            if (
                entry is None
                or entry.base_index not in self.root_indices
                or base.ref not in roots
                or inserted.intersection(base.members)
            ):
                continue
            names = {fact.name for fact in state.designations_for(affix.ref)}
            if not self.allows_affix(affix, names):
                continue
            left, right = state.visible_varnas(base), state.visible_varnas(affix)
            if (
                not left
                or not right
                or right[0].sound.removesuffix("३") not in VOWELS
                or positions[right[0].ref] != positions[left[-1].ref] + 1
            ):
                continue
            if (vowel := MidachoNtyatParah.anchor(state, base)) is not None:
                matches[base.ref] = vowel
                if (
                    entry.base_index == RADH
                    and "लिट्" not in names
                    and any(
                        fact.name == "इट्"
                        for fact in state.designations_for(right[0].ref)
                    )
                ):
                    radh_before_it.append(base.ref)
        return matches, tuple(radh_before_it)

    def _batches(
        self, matches: dict[ElementRef, Varna], radh_before_it: tuple[ElementRef, ...]
    ) -> tuple[tuple[ElementRef, ...], ...]:
        # 7.1.62 can reject the रध् application without blocking other roots.
        remaining = tuple(ref for ref in matches if ref not in radh_before_it)
        return tuple(refs for refs in (remaining, radh_before_it) if refs)

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        return self._batches(*self.matches(state))

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        matches, radh_before_it = self.matches(state)
        if targets not in self._batches(matches, radh_before_it):
            return None
        for ref in targets:
            state = insert_after(state, matches[ref], "न्", "नुम्", self.sutra_id)
        return state

    def supporting_rules(self) -> tuple[str, ...]:
        return ("7.1.58", "1.1.47")

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        matches, _ = self.matches(before)
        vowels = {matches[ref].ref for ref in targets}
        explanation = self.detail(
            "नुम् takes precedence over उपधावृद्धि. After insertion, "
            "the vowel no longer occupies the उपधा position."
        )
        return replace(
            super().record(before, after, targets),
            supporting_sutras=self.supporting_rules(),
            blocked_applications=tuple(
                BlockedApplication("7.2.116", refs, explanation)
                for refs in AtaUpadhayah().find_targets(before)
                if vowels.intersection(refs)
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        roots = ", ".join(
            group.original_form for group in before.groups if group.ref in targets
        )
        return (
            f"A vowel-initial प्रत्यय follows {roots}. "
            "Insert the न् of नुम् after the last vowel of each affected root by 1.1.47."
        )
