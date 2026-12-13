"""7.2.37 ग्रहोऽलिटि दीर्घः."""

from dataclasses import replace

from step import DerivationState, ElementRef
from sutra import Sutra
from sutras.adhyaya_01.pada_03.sutra_002 import VOWELS


class GrahoAlitiDirghah(Sutra):
    """Lengthen the ordinary इट् after monosyllabic ग्रह् outside लिट्."""

    chapter, quarter, number = 7, 2, 37
    text = "ग्रहोऽलिटि दीर्घः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/7/7.2.37.htm"
    )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        augments = {
            fact.bearer
            for fact in state.designations
            if fact.name == "इट्" and fact.sutra == "7.2.35"
        }
        if not augments:
            return ()

        groups = {group.ref: group for group in state.groups}
        targets = []
        for link in state.attachments:
            base, affix = groups[link.base], groups[link.affix]
            entry = base.dhatu_adesha or base.dhatupatha_entry
            if entry is None or entry.base_index != "09.0071" or base.components:
                continue
            if affix.original_form in {"लिट्", "लिँट्"} or any(
                fact.name == "लिट्" for fact in state.designations_for(affix.ref)
            ):
                continue
            left, right = state.visible_varnas(base), state.visible_varnas(affix)
            if (
                right
                and right[0].ref in augments
                and right[0].sound == "इ"
                and sum(varna.sound in VOWELS for varna in left) == 1
            ):
                targets.append(right[0].ref)
        return (tuple(dict.fromkeys(targets)),) if targets else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return replace(
            state,
            varnas=tuple(
                replace(varna, sound="ई") if varna.ref in targets else varna
                for varna in state.varnas
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "The इट् from 7.2.35 follows ग्रह् outside लिट्. Lengthen its इ to ई."
