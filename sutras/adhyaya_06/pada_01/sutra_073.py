"""6.1.73 छे च.

See https://ashtadhyayi.com/sutraani/6/1/73.
"""

from dataclasses import replace

from step import DerivationState, ElementRef, Step, Varna
from sutra import Sutra
from sutras.adhyaya_01.pada_01.sutra_046 import AdyantauTakitau
from sutras.adhyaya_01.pada_02.sutra_027 import UkaloJjhrasvaDirghaplutah


class Chhe(Sutra):
    """तुक् is inserted after a ह्रस्व before छ्, as in उछ् → उत्छ्.

    The तुक् is a कित्, so 1.1.46 places it at the end of the ह्रस्व, that is,
    just before the छ्.
    """

    chapter, quarter, number = 6, 1, 73
    text = "छे च"
    vowel_length = "ह्रस्व"

    def _matches(self, state: DerivationState) -> dict[ElementRef, Varna]:
        visible = state.visible_varnas()
        return {
            varna.ref: following
            for varna, following in zip(visible, visible[1:])
            if following.sound == "छ्"
            and UkaloJjhrasvaDirghaplutah.classify(varna.sound) == self.vowel_length
        }

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        return tuple((ref,) for ref in self._matches(state))

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if len(targets) != 1 or targets[0] not in self._matches(state):
            return None
        anchor = next(varna for varna in state.varnas if varna.ref == targets[0])
        return AdyantauTakitau.place_kit(state, anchor, "त्", "तुक्", self.sutra_id)

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("1.1.46",),
            rule_explanations=(
                AdyantauTakitau().detail(
                    "The final क् of तुक् is इत् by 1.3.3, making the augment कित्. "
                    "The उ is supplied for pronunciation. The visible त् is "
                    "placed at the end of the vowel, immediately before छ्."
                ),
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        following = self._matches(before)[targets[0]]
        vowel = next(varna for varna in before.varnas if varna.ref == targets[0])
        return (
            f"{vowel.sound} is {self.vowel_length} and {following.sound} follows, "
            "so तुक् is added."
        )
