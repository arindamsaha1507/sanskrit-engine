"""7.4.62 कुहोश्चुः."""

from dataclasses import replace

from step import DerivationState, ElementRef, Step
from sutras.adhyaya_07.pada_04.sutra_060 import HaladihSheshah
from sutras.adhyaya_08.pada_02._consonants import ConsonantSubstitution


class KuhoshChuh(ConsonantSubstitution):
    """Palatalize the velar or ह् in the अभ्यास."""

    chapter, quarter, number = 7, 4, 62
    text = "कुहोश्चुः"
    source_url = "https://ashtadhyayi-lite.github.io/sutra/7.4.62.html"
    replacements = dict(
        zip(("क्", "ख्", "ग्", "घ्", "ङ्", "ह्"), ("च्", "छ्", "ज्", "झ्", "ञ्", "झ्"))
    )

    def matches(self, state: DerivationState) -> tuple[ElementRef, ...]:
        groups = {f.bearer for f in state.designations if f.name == "अभ्यास"}
        pending = {
            ref for targets in HaladihSheshah().find_targets(state) for ref in targets
        }
        return tuple(
            v.ref
            for group in state.groups
            if group.ref in groups and not pending.intersection(group.members)
            for v in state.visible_varnas(group)
            if v.sound in self.replacements
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        changes = ", ".join(
            f"{v.sound} → {self.replacements[v.sound]}"
            for v in before.varnas
            if v.ref in targets
        )
        return f"In the अभ्यास, replace the velar or ह् with its च-वर्ग counterpart ({changes})."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("1.1.50", "6.1.4"),
        )
