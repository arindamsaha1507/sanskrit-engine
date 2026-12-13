"""8.3.59 आदेशप्रत्यययोः, for सन् immediately after a कवर्ग sound."""

from step import DerivationState, ElementRef
from sutras.adhyaya_01.pada_01.sutra_009 import TulyasyaprayatnamSavarnam
from sutras.adhyaya_08.pada_02._consonants import (
    ConsonantSubstitution,
    pada_ends,
    visible_for,
)


class AdeshaPratyayayoh(ConsonantSubstitution):
    chapter, quarter, number = 8, 3, 59
    text = "आदेशप्रत्यययोः"
    source_url = "https://ashtadhyayi-lite.github.io/sutra/8.3.59.html"
    replacements = {"स्": "ष्"}

    def matches(self, state: DerivationState) -> tuple[ElementRef, ...]:
        affix_starts = {
            visible[0].ref
            for group in state.groups
            if group.pratyaya is not None
            and group.pratyaya.aupadeshika == "सन्"
            and (visible := state.visible_varnas(group))
        }
        visible = visible_for(state, self.sutra_id)
        velars = TulyasyaprayatnamSavarnam.stop_vargas[0]
        ends = pada_ends(state)
        return tuple(
            current.ref
            for previous, current in zip(visible, visible[1:])
            if current.ref in affix_starts
            and current.ref not in ends
            and current.sound == "स्"
            and previous.sound in velars
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "The स् of सन् immediately follows a कवर्ग sound and becomes ष्."
