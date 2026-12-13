"""8.2.39 झलां जशोऽन्ते."""

from step import DerivationState, ElementRef
from sutras.adhyaya_08.pada_02._consonants import (
    ConsonantSubstitution,
    pada_ends,
    visible_for,
)
from sutras.adhyaya_08.pada_04.sutra_053 import _JASH


class JhalamJashoNte(ConsonantSubstitution):
    """Apply जश्त्व to झल् at an explicitly marked पद boundary."""

    chapter, quarter, number = 8, 2, 39
    text = "झलां जशोऽन्ते"
    source_url = "https://ashtadhyayi-lite.github.io/sutra/8.2.39.html"
    replacements = _JASH

    def matches(self, state: DerivationState) -> tuple[ElementRef, ...]:
        ends = pada_ends(state)
        return tuple(
            v.ref
            for v in visible_for(state, self.sutra_id)
            if v.ref in ends and v.sound in self.replacements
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
        return f"At the end of a designated पद, replace झल् by its corresponding जश्: {changes}. A following झश् is not required."
