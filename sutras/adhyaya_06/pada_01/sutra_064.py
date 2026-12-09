"""6.1.64 धात्वादेः षः सः.

See https://ashtadhyayi.com/sutraani/6/1/64.
"""

from step import DerivationState, Varna
from sutras.adhyaya_01.pada_03.sutra_002 import VOWELS
from sutras.adhyaya_06.pada_01._initial import RootInitialSutra

_NATVA_INTERVENERS = VOWELS | frozenset(
    ("ह्", "य्", "व्", "क्", "ख्", "ग्", "घ्", "ङ्", "प्", "फ्", "ब्", "भ्", "म्")
)


class DhatvaderShahSah(RootInitialSutra):
    """A धातु's initial ष् becomes स्.

    The taught spelling can already contain ष्-conditioned ष्टुत्व or णत्व.
    Infer those effects from the sounds in the same root and reverse them when
    their conditioning ष् disappears.
    """

    chapter, quarter, number = 6, 1, 64
    text = "धात्वादेः षः सः"
    old, new = "ष्", "स्"
    # The ṣ is retained in these roots (the ṣṭivu-ṣvaṣk exceptions).
    exceptions = frozenset(("ष्ठिवुँ", "ष्वष्कँ", "ष्वक्कँ"))
    # With the ष् gone, a ṣ-conditioned ट-वर्ग sound returns to त-वर्ग.
    reverts = {"ट्": "त्", "ठ्": "थ्", "ड्": "द्", "ढ्": "ध्", "ण्": "न्"}

    def _dependent_reversions(
        self, state: DerivationState, visible: tuple[Varna, ...]
    ) -> tuple[Varna, ...]:
        reverted = super()._dependent_reversions(state, visible)
        num = {fact.bearer for fact in state.designations if fact.name == "नुम्"}
        for varna in visible[1:]:
            if varna.sound == "ण्":
                return reverted if varna in reverted else (*reverted, varna)
            # र् and another ष् can independently cause णत्व.
            if varna.sound.removesuffix("३") not in _NATVA_INTERVENERS and (
                varna.ref not in num or varna.sound in {"र्", "ष्"}
            ):
                break
        return reverted
