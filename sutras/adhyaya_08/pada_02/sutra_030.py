"""8.2.30 चोः कुः."""

from step import DerivationState, ElementRef
from sutras.adhyaya_08.pada_02._consonants import BeforeJhalOrPadaEnd


class ChohKuh(BeforeJhalOrPadaEnd):
    """Replace च-वर्ग by corresponding क-वर्ग before झल् or at पदान्त."""

    chapter, quarter, number = 8, 2, 30
    text = "चोः कुः"
    source_url = "https://ashtadhyayi-lite.github.io/sutra/8.2.30.html"
    replacements = dict(zip(("च्", "छ्", "ज्", "झ्", "ञ्"), ("क्", "ख्", "ग्", "घ्", "ङ्")))

    def matches(self, state: DerivationState) -> tuple[ElementRef, ...]:
        # The later अपवाद remains decisive after it has applied, even though
        # the earlier rule's projection still sees the original palatal.
        resolved = {
            v.ref
            for v in state.varnas
            if any(rule == "8.2.36" for rule, _ in v.sound_history)
        }
        return tuple(ref for ref in super().matches(state) if ref not in resolved)

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        # A block on one palatal must leave unrelated palatals eligible.
        return tuple((ref,) for ref in self.matches(state))
