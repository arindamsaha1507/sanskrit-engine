"""7.1.101 उपधायाश्च."""

from dataclasses import replace

from step import DerivationState, ElementRef, Step
from sutra import Sutra
from sutras.adhyaya_01.pada_01.sutra_065 import AloNtyatPurvaUpadha
from sutras.adhyaya_07.pada_03.sutra_084 import substitute_vowels

IR_REPLACEMENT: dict[str, tuple[str, ...]] = {"ॠ": ("इ", "र्")}


class UpadhayashCha(Sutra):
    """Replace ॠ in a verbal base's उपधा with इ followed by र्."""

    chapter, quarter, number = 7, 1, 101
    text = "उपधायाश्च"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/7/7.1.101.htm"
    )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        roots = {fact.bearer for fact in state.designations if fact.name == "धातु"}
        affixes = {fact.bearer for fact in state.designations if fact.name == "प्रत्यय"}
        groups = {group.ref: group for group in state.groups}
        targets = []
        for link in state.attachments:
            if link.base not in roots or link.affix not in affixes:
                continue
            upadha = AloNtyatPurvaUpadha.of(state, groups[link.base])
            if upadha is not None and upadha.sound == "ॠ":
                targets.append(upadha.ref)
        return (tuple(dict.fromkeys(targets)),) if targets else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return substitute_vowels(state, targets, IR_REPLACEMENT)

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "Replace the base's उपधा ॠ with इ. By 1.1.51 उरण् रपरः, र् follows the इ."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("7.1.100", "1.1.51", "1.1.65"),
        )
