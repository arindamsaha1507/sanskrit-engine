"""1.1.46 आद्यन्तौ टकितौ.

See https://ashtadhyayi.com/sutraani/1/1/46.
"""

from step import DerivationState, ElementRef, Varna
from sutra import Sutra
from sutras._augment import insert_after


class AdyantauTakitau(Sutra):
    """A टित् augment goes at the start of what it augments, a कित् at the end.

    This paribhāṣā only places a कित् augment, such as the तुक् of 6.1.73, so it
    never changes a derivation by itself. The टित् case is not needed yet.
    """

    chapter, quarter, number = 1, 1, 46
    text = "आद्यन्तौ टकितौ"
    source_url = "https://ashtadhyayi.com/sutraani/1/1/46"

    @staticmethod
    def place_kit(
        state: DerivationState,
        base: Varna,
        sound: str,
        designation: str,
        sutra_id: str,
    ) -> DerivationState:
        """Insert a कित् augment at the end of `base`."""
        return insert_after(state, base, sound, designation, sutra_id)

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
        return "A कित् augment is placed at the end of what it augments."
