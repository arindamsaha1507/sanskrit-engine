"""6.1.6 जक्षित्यादयः षट्."""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef
from sutra import Sutra


class JakshityadayahShat(Sutra):
    """Assign अभ्यस्त to जक्ष् and the six following अदादि roots."""

    chapter, quarter, number = 6, 1, 6
    text = "जक्षित्यादयः षट्"
    source_url = "https://ashtadhyayi.com/sutraani/lsk345"

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        assigned = {f.bearer for f in state.designations if f.name == "अभ्यस्त"}
        refs = tuple(
            group.ref
            for group in state.groups
            if (entry := group.dhatu_adesha or group.dhatupatha_entry) is not None
            and entry.gana == 2
            and "जक्षित्यादिः" in entry.antarganas
            and group.ref not in assigned
            and state.visible_varnas(group)
            and any(f.name == "धातु" for f in state.designations_for(group.ref))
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
            + tuple(Designation(ref, "अभ्यस्त", self.sutra_id) for ref in targets),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return (
            "Assign अभ्यस्त-संज्ञा to the जक्षित्यादि root. "
            "The rule covers जक्ष् and the six following अदादि roots."
        )
