"""1.2.27 ऊकालोऽज्झ्रस्वदीर्घप्लुतः.

See https://ashtadhyayi.com/sutraani/1/2/27.
"""

from step import DerivationState, ElementRef
from sutra import Sutra

_HRASVA_TO_DIRGHA = {"अ": "आ", "इ": "ई", "उ": "ऊ", "ऋ": "ॠ", "ऌ": "ॡ"}
_DIRGHA = frozenset((*_HRASVA_TO_DIRGHA.values(), "ए", "ऐ", "ओ", "औ"))
_PLUTA_MARK = "३"


class UkaloJjhrasvaDirghaplutah(Sutra):
    """An अच् is ह्रस्व, दीर्घ or प्लुत by the time it takes, like उ, ऊ or ऊ३.

    This saṃjñā never changes a derivation by itself. The varṇa model stores
    quality and length together, so the lengths are read from the sound, and the
    pluta mark is the "३" suffix.
    """

    chapter, quarter, number = 1, 2, 27
    text = "ऊकालोऽज्झ्रस्वदीर्घप्लुतः"

    @staticmethod
    def classify(sound: str) -> str | None:
        """Return ह्रस्व, दीर्घ or प्लुत, or None if the sound is not an अच्."""
        if sound.endswith(_PLUTA_MARK) and sound.removesuffix(_PLUTA_MARK) in (
            _DIRGHA | _HRASVA_TO_DIRGHA.keys()
        ):
            return "प्लुत"
        if sound in _HRASVA_TO_DIRGHA:
            return "ह्रस्व"
        return "दीर्घ" if sound in _DIRGHA else None

    @staticmethod
    def dirgha_of(sound: str) -> str | None:
        """Return the दीर्घ सवर्ण of a ह्रस्व, which it takes in its place."""
        return _HRASVA_TO_DIRGHA.get(sound)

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
        return "An अच् is ह्रस्व, दीर्घ or प्लुत according to the time it takes."
