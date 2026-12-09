"""6.1.73 छे च.

See https://ashtadhyayi.com/sutraani/6/1/73.
"""

from step import DerivationState, ElementRef, Varna
from sutra import Sutra
from sutras._augment import insert_after
from sutras.adhyaya_01.pada_02.sutra_027 import UkaloJjhrasvaDirghaplutah


class Chhe(Sutra):
    """तुक् is inserted after a ह्रस्व before छ्, as in उछ् → उत्छ्.

    The तुक् is a कित्, so 1.1.46 places it at the end of the ह्रस्व, that is,
    just before the छ्. The दीर्घ case of 6.1.75 is not modelled.
    """

    chapter, quarter, number = 6, 1, 73
    text = "छे च"

    def _matches(self, state: DerivationState) -> dict[ElementRef, Varna]:
        visible = state.visible_varnas()
        return {
            varna.ref: following
            for varna, following in zip(visible, visible[1:])
            if following.sound == "छ्"
            and UkaloJjhrasvaDirghaplutah.classify(varna.sound) == "ह्रस्व"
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
        return insert_after(state, anchor, "त्", "तुक्", self.sutra_id)

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        following = self._matches(before)[targets[0]]
        vowel = next(varna for varna in before.varnas if varna.ref == targets[0])
        return f"{vowel.sound} is ह्रस्व and {following.sound} follows, so तुक् is added."
