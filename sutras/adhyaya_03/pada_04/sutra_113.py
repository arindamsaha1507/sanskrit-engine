"""3.4.113 तिङ्शित्सार्वधातुकम्."""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef
from sutra import Sutra
from sutras.adhyaya_03.pada_04._dhatu_affixes import sarvadhatuka_kind


class TingshitSarvadhatukam(Sutra):
    """Designate तिङ् and शित् affixes prescribed from a धातु as सार्वधातुक.

    शित् is determined from recorded इत् facts, including elided markers.
    Nominal शस् is excluded by the धातोः scope. Later special rules for
    particular lakāras (3.4.115 onwards) are not implemented here.
    """

    chapter, quarter, number = 3, 4, 113
    text = "तिङ्शित्सार्वधातुकम्"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/3/3.4.113.htm"
    )
    designation = "सार्वधातुक"
    kind = True

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        refs = tuple(
            g.ref
            for g in state.groups
            if any(f.name == "प्रत्यय" for f in state.designations_for(g.ref))
            and not any(
                f.name in {"सार्वधातुक", "आर्धधातुक"} for f in state.designations_for(g.ref)
            )
            and sarvadhatuka_kind(state, g) is self.kind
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
            + tuple(
                Designation(ref, self.designation, self.sutra_id) for ref in targets
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "These affixes are prescribed from a धातु and are तिङ् or have श् as इत्, so they receive सार्वधातुक-संज्ञा."
