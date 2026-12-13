"""7.4.79 सन्यतः."""

from step import DerivationState, ElementRef
from sutra import Sutra
from sutras.adhyaya_06.pada_01.sutra_009 import san_abhyasas
from sutras.adhyaya_07.pada_03.sutra_084 import substitute_vowels
from sutras.adhyaya_07.pada_04.sutra_059 import Hrasvah


class Sanyatah(Sutra):
    """Replace final short अ of the अभ्यास in a सन् derivation with इ."""

    chapter, quarter, number = 7, 4, 79
    text = "सन्यतः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/7/7.4.79.htm"
    )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        if Hrasvah().find_targets(state):
            return ()
        refs = tuple(
            sounds[-1].ref
            for copy, _ in san_abhyasas(state)
            if (sounds := state.visible_varnas(copy)) and sounds[-1].sound == "अ"
        )
        return (refs,) if refs else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return substitute_vowels(state, targets, {"अ": ("इ",)})

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "The अभ्यास ends in short अ in a सन् derivation. Substitute इ."
