"""1.3.6 षः प्रत्ययस्य."""

from step import DerivationState, Varna, VarnaGroup
from sutras.adhyaya_01.pada_03._it import EdgeItSutra


class ShahPratyayasya(EdgeItSutra):
    """Assign इत् to a taught affix's initial ष्."""

    chapter, quarter, number = 1, 3, 6
    text = "षः प्रत्ययस्य"

    def accepts(self, state: DerivationState, group: VarnaGroup, varna: Varna) -> bool:
        return varna.sound == "ष्"
