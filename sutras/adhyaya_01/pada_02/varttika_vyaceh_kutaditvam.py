"""The कुटादि treatment of व्यच् before कृत् affixes other than अस्."""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef
from sutra import Sutra

VYACH = "06.0013"
KUTADIVAT = "कुटादिवत्"


class VyacehKutaditvamAnasi(Sutra):
    chapter = quarter = number = 0
    text = "व्यचेः कुटादित्वमनसि"
    source_url = "https://ashtadhyayi.com/balamanorama/48?scroll=balamanorama-82021"

    @property
    def sutra_id(self) -> str:
        return "varttika.vyaceh-kutaditvam"

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        groups = {group.ref: group for group in state.groups}
        targets = []
        for link in state.attachments:
            entry = groups[link.base].dhatupatha_entry
            if entry is None or entry.base_index != VYACH:
                continue
            affix = groups[link.affix].pratyaya
            if affix is None or affix.aupadeshika in {"अस्", "असुन्"}:
                continue
            names = {fact.name for fact in state.designations_for(link.affix)}
            try:
                source = tuple(map(int, affix.introduced_by.split(".")))
            except ValueError:
                source = ()
            is_krt = "कृत्" in names or (3, 1, 93) <= source < (3, 4, 77)
            if is_krt and "प्रत्यय" in names and not names & {"उपदेश", KUTADIVAT}:
                targets.append(link.affix)
        return (tuple(dict.fromkeys(targets)),) if targets else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return replace(
            state,
            designations=state.designations
            + tuple(Designation(ref, KUTADIVAT, self.sutra_id) for ref in targets),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "For this कृत् affix after व्यच्, 1.2.1 treats the root as कुटादि. The affix अस् is excluded."
