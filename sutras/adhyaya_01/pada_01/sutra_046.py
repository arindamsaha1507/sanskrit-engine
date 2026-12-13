"""1.1.46 आद्यन्तौ टकितौ.

See https://ashtadhyayi.com/sutraani/1/1/46.
"""

from step import DerivationState, ElementRef, Varna
from sutra import Sutra
from sutras._augment import insert_after


class AdyantauTakitau(Sutra):
    """A टित् augment goes at the start of what it augments, a कित् at the end.

    This paribhāṣā places कित् (तुक्) and टित् (इट्) augments when invoked
    by their prescribing rules; it never changes a derivation by itself.
    """

    chapter, quarter, number = 1, 1, 46
    text = "आद्यन्तौ टकितौ"
    source_url = "https://ashtadhyayi.com/sutraani/1/1/46"

    @staticmethod
    def place_tit(
        state: DerivationState,
        base: Varna,
        sound: str,
        designation: str,
        sutra_id: str,
    ) -> DerivationState:
        """Insert a टित् augment before the first visible sound of its host."""
        return insert_after(state, base, sound, designation, sutra_id, before=True)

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
        return "A टित् augment is placed at the beginning, and a कित् augment at the end, of what it augments."
