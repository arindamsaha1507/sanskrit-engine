"""3.1.98 पोरदुपधात्."""

from step import DerivationState, ElementRef, VarnaGroup
from sutras.adhyaya_03.pada_01.sutra_097 import AchoYat
from sutras.adhyaya_03.pada_01.sutra_100 import YAM_UPARAME

LABIAL_STOPS_AND_NASAL = frozenset({"प्", "फ्", "ब्", "भ्", "म्"})


class PorAdupadhaat(AchoYat):
    chapter, quarter, number = 3, 1, 98
    text = "पोरदुपधात्"
    source_url = "https://brijs.github.io/ashtadhyayi-explorer/sutra/3.1.98/"

    def eligible(self, state: DerivationState, group: VarnaGroup) -> bool:
        entry = group.dhatu_adesha or group.dhatupatha_entry
        if entry is not None and entry.base_index in YAM_UPARAME:
            # 3.1.100 supplies the यत् route for यम् उपरमे and limits it to unprefixed use.
            return False
        sounds = state.visible_varnas(group)
        return (
            len(sounds) >= 2
            and sounds[-2].sound == "अ"
            and sounds[-1].sound in LABIAL_STOPS_AND_NASAL
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return (
            "Attach यत् after a धातु ending in प्, फ्, ब्, भ् or म् with short अ as its उपधा."
        )
