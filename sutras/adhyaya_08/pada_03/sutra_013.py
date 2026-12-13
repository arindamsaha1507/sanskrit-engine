"""8.3.13 ढो ढे लोपः."""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef, Step
from sutra import Sutra
from sutras.adhyaya_08.pada_02._consonants import visible_for


class DhoDheLopah(Sutra):
    """Elide the first of two adjacent ढ् sounds, including ढ् from ष्टुत्व."""

    chapter, quarter, number = 8, 3, 13
    text = "ढो ढे लोपः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/8/8.3.13.htm"
    )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        # The Kāśikā allows the following ढ् produced by 8.4.41 to trigger lopa.
        shtutva = {
            v.ref
            for v in state.visible_varnas()
            if v.sound == "ढ्" and ("8.4.41", "ध्") in v.sound_history
        }
        visible = visible_for(state, self.sutra_id)
        refs = tuple(
            left.ref
            for left, right in zip(visible, visible[1:])
            if left.sound == "ढ्"
            and (right.sound == "ढ्" or (right.sound == "ध्" and right.ref in shtutva))
        )
        return (refs,) if refs else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return replace(
            state,
            varnas=tuple(
                replace(varna, lupta=True) if varna.ref in targets else varna
                for varna in state.varnas
            ),
            designations=state.designations
            + tuple(Designation(ref, "लोप", self.sutra_id) for ref in targets),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "Elide ढ् immediately before another ढ्. The following ढ् produced by 8.4.41 is visible to this rule."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("1.1.60", "8.2.1"),
        )
