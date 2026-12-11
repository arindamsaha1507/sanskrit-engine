"""8.2.40 झषस्तथोर्धोऽधः."""

from step import DerivationState, ElementRef
from sutras.adhyaya_08.pada_02._consonants import (
    ConsonantSubstitution,
    JHASH_ASPIRATES,
    visible_for,
)


class JhashasTathorDhoDhah(ConsonantSubstitution):
    """त्/थ् becomes ध् after झष्, except in the धा (दधाति) root."""

    chapter, quarter, number = 8, 2, 40
    text = "झषस्तथोर्धोऽधः"
    source_url = "https://ashtadhyayi-lite.github.io/sutra/8.2.40.html"
    replacements = {"त्": "ध्", "थ्": "ध्"}

    def matches(self, state: DerivationState) -> tuple[ElementRef, ...]:
        visible = visible_for(state, self.sutra_id)
        dha = {
            ref
            for group in state.groups
            if group.dhatupatha_entry is not None
            and group.dhatupatha_entry.dhatu == "धा"
            for ref in group.members
        }
        return tuple(
            right.ref
            for left, right in zip(visible, visible[1:])
            if left.sound in JHASH_ASPIRATES
            and right.sound in self.replacements
            and left.ref not in dha
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "त्/थ् immediately follows झष् (झ्, भ्, घ्, ढ्, ध्), outside the धा-root exception. Replace it by ध्; subsequent जश्त्व or ष्टुत्व is a separate step."
