"""6.1.77 इको यणचि."""

from dataclasses import replace

from step import DerivationState, ElementRef, Step
from sutra import Sutra
from sutras.adhyaya_06.pada_01.sutra_078 import AC
from sutras.adhyaya_07.pada_03.sutra_084 import substitute_vowels

YAN: dict[str, tuple[str, ...]] = {
    "इ": ("य्",),
    "ई": ("य्",),
    "उ": ("व्",),
    "ऊ": ("व्",),
    "ऋ": ("र्",),
    "ॠ": ("र्",),
    "ऌ": ("ल्",),
    "ॡ": ("ल्",),
}
VOCALIC_LIQUIDS = frozenset({"ऋ", "ॠ", "ऌ", "ॡ"})


class IkoYanAchi(Sutra):
    """Replace इक् with the corresponding यण् before an असवर्ण vowel."""

    chapter, quarter, number = 6, 1, 77
    text = "इको यणचि"
    source_url = "https://ashtadhyayi-lite.github.io/sutra/6.1.77.html"

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        visible = state.visible_varnas()
        protected = {fact.bearer for fact in state.designations if fact.name == "प्रगृह्य"}
        protected |= {
            member
            for group in state.groups
            if group.ref in protected
            for member in group.members
        }
        refs = tuple(
            left.ref
            for left, right in zip(visible, visible[1:])
            if left.sound in YAN
            and left.ref not in protected
            and (following := right.sound.removesuffix("३")) in AC
            # The savarṇa junction belongs to 6.1.101. ऋ and ऌ are savarṇa here.
            and YAN[left.sound] != YAN.get(following)
            and not (left.sound in VOCALIC_LIQUIDS and following in VOCALIC_LIQUIDS)
        )
        return (refs,) if refs else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return substitute_vowels(state, targets, YAN)

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        changes = ", ".join(
            f"{v.sound} → {YAN[v.sound][0]}" for v in before.varnas if v.ref in targets
        )
        return f"इक् immediately precedes a vowel in संहिता. Substitute the corresponding यण् ({changes})."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("1.1.50", "1.3.10"),
        )
