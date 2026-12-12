"""7.4.60 हलादिः शेषः."""

from dataclasses import replace

from step import DerivationState, ElementRef
from sutra import Sutra


class HaladihSheshah(Sutra):
    """In an अभ्यास, retain the initial consonant and elide other consonants."""

    chapter, quarter, number = 7, 4, 60
    text = "हलादिः शेषः"
    source_url = "https://brijs.github.io/ashtadhyayi-explorer/sutra/7.4.60/"

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        groups = {f.bearer for f in state.designations if f.name == "अभ्यास"}
        refs = tuple(
            v.ref
            for group in state.groups
            if group.ref in groups
            for v in state.visible_varnas(group)[1:]
            if v.sound.endswith("्")
        )
        return (refs,) if refs else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return replace(
            state,
            varnas=tuple(
                replace(v, lupta=True) if v.ref in targets else v for v in state.varnas
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "Retain the initial consonant of the अभ्यास along with its vowel. Elide the other consonants in the copy."
