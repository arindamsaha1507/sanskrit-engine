"""1.1.47 मिदचोऽन्त्यात्परः.

See https://ashtadhyayi.com/sutraani/1/1/47.
"""

from step import DerivationState, ElementRef, Varna, VarnaGroup
from sutra import Sutra
from sutras.adhyaya_01.pada_03.sutra_002 import VOWELS


class MidachoNtyatParah(Sutra):
    """Place a मित् augment after the last vowel of the form it augments.

    This paribhāṣā only locates the position for rules that introduce a मित्,
    such as 7.1.58, so it never changes a derivation by itself.
    """

    chapter, quarter, number = 1, 1, 47
    text = "मिदचोऽन्त्यात्परः"
    source_url = "https://ashtadhyayi.com/sutraani/1/1/47"

    @staticmethod
    def anchor(state: DerivationState, group: VarnaGroup) -> Varna | None:
        """Find the last visible vowel, after which the augment is placed."""
        vowels = [
            varna
            for varna in state.visible_varnas(group)
            if varna.sound.removesuffix("३") in VOWELS
        ]
        return vowels[-1] if vowels else None

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        return ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        return None

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "A मित् augment follows the last vowel."
