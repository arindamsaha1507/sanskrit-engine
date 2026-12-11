"""8.4.55 खरि च."""

from dataclasses import replace

from pratyahara import adir_antyena_sah_eta
from step import DerivationState, ElementRef, Step
from sutras.adhyaya_01.pada_01.sutra_071 import AdirAntyenaSaheta
from sutras.adhyaya_08.pada_02._consonants import ConsonantSubstitution, visible_for

KHAR = frozenset(adir_antyena_sah_eta("ख्", "र्")[0].sounds)


class KhariCha(ConsonantSubstitution):
    """Replace झल् by its nearest चर् before खर् in संहिता.

    Already-चर् stops and श्/ष्/स् are unchanged and need no trace step.
    This rule does not supply optional चर्त्व at a pause (8.4.56).
    """

    chapter, quarter, number = 8, 4, 55
    text = "खरि च"
    source_url = "https://ashtadhyayi-lite.github.io/sutra/8.4.55.html"
    replacements = {
        **dict.fromkeys(("ख्", "ग्", "घ्", "ह्"), "क्"),
        **dict.fromkeys(("छ्", "ज्", "झ्"), "च्"),
        **dict.fromkeys(("ठ्", "ड्", "ढ्"), "ट्"),
        **dict.fromkeys(("थ्", "द्", "ध्"), "त्"),
        **dict.fromkeys(("फ्", "ब्", "भ्"), "प्"),
    }

    def matches(self, state: DerivationState) -> tuple[ElementRef, ...]:
        visible = visible_for(state, self.sutra_id)
        return tuple(
            left.ref
            for left, right in zip(visible, visible[1:])
            if left.sound in self.replacements and right.sound in KHAR
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        changes = ", ".join(
            v.sound + " → " + self.replacements[v.sound]
            for v in visible_for(before, self.sutra_id)
            if v.ref in targets
        )
        return f"In संहिता, झल् immediately precedes खर्. Apply चर्त्व, preserving the place of articulation: {changes}."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        visible = visible_for(before, self.sutra_id)
        return replace(
            super().record(before, after, targets),
            rule_explanations=tuple(
                AdirAntyenaSaheta().membership(right.sound, "खर्", "ख्", "र्")
                for left, right in zip(visible, visible[1:])
                if left.ref in targets
            ),
        )
