"""7.1.62 नेट्यलिटि रधेः."""

from dataclasses import replace

from step import DerivationState, ElementRef, Step
from sutra import Sutra
from sutras.adhyaya_07.pada_01.sutra_061 import RadhijabhorAchi


class NetyAlitiRadheh(Sutra):
    """Block नुम् for रध् before prefixed इट् outside लिट्."""

    chapter, quarter, number = 7, 1, 62
    text = "नेट्यलिटि रधेः"
    source_url = "https://sanskritvidya.com/panini/7/1/62"

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        _, refs = RadhijabhorAchi().matches(state)
        return (refs,) if refs else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        return state if targets in self.find_targets(state) else None

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(super().record(before, after, targets), blocked_sutra="7.1.61")

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "रध् is followed by a प्रत्यय beginning with इट् outside लिट्. 7.1.62 blocks the नुम् proposed by 7.1.61."
