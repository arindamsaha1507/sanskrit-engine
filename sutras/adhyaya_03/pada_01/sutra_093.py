"""3.1.93 कृदतिङ्."""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef, Step
from sutra import Sutra
from sutras.adhyaya_03.pada_04._dhatu_affixes import in_dhatoh_heading, is_ting


class KridAting(Sutra):
    """Assign कृत् to प्रत्ययs other than तिङ् under 3.1.91 धातोः.

    The heading's scope is narrower than all affixes prescribed from a धातु.
    For example, णिच् introduced by 3.1.25 belongs to the earlier सनादि series.
    """

    chapter, quarter, number = 3, 1, 93
    text = "कृदतिङ्"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/3/3.1.93.htm"
    )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        refs = []
        for group in state.groups:
            affix = group.pratyaya
            if affix is None or affix.dhatoh is False or not in_dhatoh_heading(affix):
                continue
            names = {fact.name for fact in state.designations_for(group.ref)}
            if (
                "प्रत्यय" in names
                and not names & {"तिङ्", "कृत्", "तद्धित"}
                and not is_ting(affix)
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
            + tuple(Designation(ref, "कृत्", self.sutra_id) for ref in targets),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "The प्रत्यय falls under 3.1.91 धातोः and is outside the तिङ् series, so it receives कृत्-संज्ञा."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets), supporting_sutras=("3.1.91",)
        )
