"""1.3.4 न विभक्तौ तुस्माः.

See https://ashtadhyayi.com/sutraani/1/3/4.
"""

from dataclasses import replace

from step import DerivationState, ElementRef, Step, Varna, VarnaGroup
from sutras.adhyaya_01.pada_03._it import EdgeItSutra

TUSMAH = frozenset(("त्", "थ्", "द्", "ध्", "न्", "स्", "म्"))


class NaVibhaktauTusmah(EdgeItSutra):
    """Block the final-consonant इत् rule in a विभक्ति."""

    chapter, quarter, number = 1, 3, 4
    text = "न विभक्तौ तुस्माः"
    anitya = True
    initial = False
    required_designations = ("विभक्ति",)

    @staticmethod
    def exception_source(group: VarnaGroup) -> str | None:
        affix = group.pratyaya
        if affix is not None and (affix.aupadeshika, affix.introduced_by) == (
            "अत्",
            "5.3.12",
        ):
            return affix.introduced_by
        return None

    def accepts(self, state: DerivationState, group: VarnaGroup, varna: Varna) -> bool:
        is_vibhakti = any(
            fact.name == "विभक्ति" for fact in state.designations_for(group.ref)
        )
        return (
            varna.sound in TUSMAH
            and is_vibhakti
            and self.exception_source(group) is None
        )

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if len(targets) == 1 and targets[0] in self.matches(state):
            return state
        return None

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(super().record(before, after, targets), blocked_sutra="1.3.3")

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        group, varna = self.matches(before)[targets[0]]
        return f"{group.original_form} is a विभक्ति. 1.3.4 blocks 1.3.3 for its final {varna.sound}."
