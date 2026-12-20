"""6.4.65 ईद्यति."""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef
from sutra import Sutra
from sutras.adhyaya_07.pada_03.sutra_084 import substitute_vowels


class Idyati(Sutra):
    chapter, quarter, number = 6, 4, 65
    text = "ईद्यति"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/6/6.4.65.htm"
    )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        groups = {group.ref: group for group in state.groups}
        refs = tuple(
            left[-1].ref
            for link in state.attachments
            if (affix := groups[link.affix]).pratyaya is not None
            and affix.pratyaya.aupadeshika == "यत्"
            and "आर्धधातुक" in {fact.name for fact in state.designations_for(affix.ref)}
            and (left := state.visible_varnas(groups[link.base]))
            and left[-1].sound == "आ"
        )
        return (refs,) if refs else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        changed = substitute_vowels(state, targets, {"आ": ("ई",)})
        return replace(
            changed,
            designations=(
                *changed.designations,
                *(Designation(ref, "आदेश", self.sutra_id) for ref in targets),
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "Replace final आ with ई before यत्; subsequent गुण gives ए."
