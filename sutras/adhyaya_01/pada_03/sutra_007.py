"""1.3.7 चुटू.

See https://ashtadhyayi.com/sutraani/ssk107 and
https://ashtadhyayi.com/sutraani/5.3.53 for the retained initials.
"""

from step import DerivationState, Varna, VarnaGroup
from sutras.adhyaya_01.pada_03._it import EdgeItSutra

_CHU_TU = frozenset(("च्", "छ्", "ज्", "झ्", "ञ्", "ट्", "ठ्", "ड्", "ढ्", "ण्"))
_RETAINED_INITIALS = frozenset(("छ्", "झ्", "ठ्", "ढ्"))
_AFFIX_EXCEPTIONS = frozenset(("चुञ्चुप्", "चणप्", "चरट्", "जातीयर्", "टिटञ्", "जाहच्", "टीटञ्"))


class Chutu(EdgeItSutra):
    """Assign इत् to an initial च-वर्ग or ट-वर्ग sound in an affix."""

    chapter, quarter, number = 1, 3, 7
    text = "चुटू"
    anitya = True

    def accepts(self, state: DerivationState, group: VarnaGroup, varna: Varna) -> bool:
        return (
            varna.sound in _CHU_TU
            and varna.sound not in _RETAINED_INITIALS
            and group.original_form not in _AFFIX_EXCEPTIONS
        )
