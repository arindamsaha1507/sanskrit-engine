"""3.1.95 कृत्याः."""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef
from sutra import Sutra


class Krityah(Sutra):
    """Assign कृत्य to कृत् affixes from 3.1.96 up to 3.1.133 ण्वुल्तृचौ."""

    chapter, quarter, number = 3, 1, 95
    text = "कृत्याः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/3/3.1.95.htm"
    )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        refs = []
        for group in state.groups:
            if group.pratyaya is None:
                continue
            try:
                source = tuple(map(int, group.pratyaya.introduced_by.split(".")))
            except ValueError:
                continue
            names = {fact.name for fact in state.designations_for(group.ref)}
            if (
                (3, 1, 96) <= source < (3, 1, 133)
                and "कृत्" in names
                and "कृत्य" not in names
            ):
                refs.append(group.ref)
        return (tuple(refs),) if refs else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return replace(
            state,
            designations=state.designations
            + tuple(Designation(ref, "कृत्य", self.sutra_id) for ref in targets),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return (
            "The affix falls in the series beginning at 3.1.96 and receives कृत्य-संज्ञा."
        )
