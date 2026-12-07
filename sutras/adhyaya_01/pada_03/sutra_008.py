"""1.3.8 लशक्वतद्धिते."""

from step import DerivationState, Varna, VarnaGroup
from sutras.adhyaya_01.pada_03._it import EdgeItSutra

_LA_SHA_KU = frozenset(("ल्", "श्", "क्", "ख्", "ग्", "घ्", "ङ्"))


class Lashakvataddhite(EdgeItSutra):
    """Assign इत् to an initial ल्, श्, or क-वर्ग sound outside तद्धित."""

    chapter, quarter, number = 1, 3, 8
    text = "लशक्वतद्धिते"

    def accepts(self, state: DerivationState, group: VarnaGroup, varna: Varna) -> bool:
        return (
            varna.sound in _LA_SHA_KU
            and group.pratyaya is not None
            and group.pratyaya.taddhita is False
            and all(fact.name != "तद्धित" for fact in state.designations_for(group.ref))
        )
