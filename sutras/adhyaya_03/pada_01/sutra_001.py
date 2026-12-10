"""3.1.1 प्रत्ययः — the affix heading through the end of chapter five."""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef
from sutra import Sutra


class Pratyayah(Sutra):
    """Assign प्रत्यय to explicitly introduced affixes under the heading."""

    chapter, quarter, number = 3, 1, 1
    text = "प्रत्ययः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/3/3.1.1.htm"
    )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        refs = tuple(
            g.ref
            for g in state.groups
            if g.pratyaya is not None
            and not any(f.name == "प्रत्यय" for f in state.designations_for(g.ref))
        )
        return (refs,) if refs else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return replace(
            state,
            designations=state.designations
            + tuple(Designation(ref, "प्रत्यय", self.sutra_id) for ref in targets),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "The introduced affix receives प्रत्यय-संज्ञा under the प्रत्ययः heading."
