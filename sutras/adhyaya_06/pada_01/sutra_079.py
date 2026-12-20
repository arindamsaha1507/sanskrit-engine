"""6.1.79 वान्तो यि प्रत्यये."""

from step import DerivationState, ElementRef
from sutra import Sutra
from sutras.adhyaya_07.pada_03.sutra_084 import substitute_vowels


VANTA_SUBSTITUTES: dict[str, tuple[str, ...]] = {"ओ": ("अ", "व्"), "औ": ("आ", "व्")}


class VantoYiPratyaye(Sutra):
    chapter, quarter, number = 6, 1, 79
    text = "वान्तो यि प्रत्यये"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/6/6.1.79.htm"
    )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        visible = state.visible_varnas()
        affix_initials = {
            part[0].ref
            for group in state.groups
            if "प्रत्यय" in {fact.name for fact in state.designations_for(group.ref)}
            and (part := state.visible_varnas(group))
        }
        refs = tuple(
            left.ref
            for left, right in zip(visible, visible[1:])
            if left.sound in VANTA_SUBSTITUTES
            and right.sound == "य्"
            and right.ref in affix_initials
        )
        # Keep each junction independent so 6.1.80 cannot block unrelated bases.
        return tuple((ref,) for ref in refs)

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return substitute_vowels(state, targets, VANTA_SUBSTITUTES)

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "Before a य्-initial प्रत्यय, replace ओ with अव् and औ with आव्."
