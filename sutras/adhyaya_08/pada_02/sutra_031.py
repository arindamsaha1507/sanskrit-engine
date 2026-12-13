"""8.2.31 हो ढः."""

from step import DerivationState, ElementRef
from sutras.adhyaya_08.pada_02._consonants import BeforeJhalOrPadaEnd


class HoDhah(BeforeJhalOrPadaEnd):
    """Replace ह् by ढ् before झल् or at पदान्त; later exceptions are separate."""

    chapter, quarter, number = 8, 2, 31
    text = "हो ढः"
    source_url = "https://ashtadhyayi-lite.github.io/sutra/8.2.31.html"
    replacements = {"ह्": "ढ्"}

    def matches(self, state: DerivationState) -> tuple[ElementRef, ...]:
        # 8.2.31 still sees ह् under पूर्वत्रासिद्धम् after the अपवाद has acted.
        resolved = {
            v.ref
            for v in state.varnas
            if ("8.2.32", "ह्") in v.sound_history or ("8.2.34", "ह्") in v.sound_history
        }
        return tuple(ref for ref in super().matches(state) if ref not in resolved)
