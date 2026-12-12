"""7.4.59 ह्रस्वः, for the आ of the 3.1.6 अभ्यास."""

from step import DerivationState, ElementRef
from sutra import Sutra
from sutras.adhyaya_06.pada_01.sutra_009 import san_abhyasas
from sutras.adhyaya_07.pada_03.sutra_084 import substitute_vowels


class Hrasvah(Sutra):
    """Shorten the अभ्यास आ to अ in the 3.1.6 derivation."""

    chapter, quarter, number = 7, 4, 59
    text = "ह्रस्वः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/7/7.4.59.htm"
    )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        refs = tuple(
            sounds[-1].ref
            for copy, suffix in san_abhyasas(state)
            if suffix.pratyaya is not None
            and suffix.pratyaya.introduced_by == "3.1.6"
            and (sounds := state.visible_varnas(copy))
            and sounds[-1].sound == "आ"
        )
        return (refs,) if refs else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return substitute_vowels(state, targets, {"आ": ("अ",)})

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "Shorten the अभ्यास vowel आ to अ. The base vowel is retained."
