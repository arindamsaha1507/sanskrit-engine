"""8.2.37 एकाचो बशो भष् झषन्तस्य स्ध्वोः, for बध् before सन्."""

from step import DerivationState, ElementRef
from sutras.adhyaya_08.pada_02._consonants import ConsonantSubstitution, visible_for


class EkachoBashoBhash(ConsonantSubstitution):
    """Apply भष्भाव to the initial ब् of बध् before सन्."""

    chapter, quarter, number = 8, 2, 37
    text = "एकाचो बशो भष् झषन्तस्य स्ध्वोः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/8/8.2.37.htm"
    )
    replacements = {"ब्": "भ्"}

    def matches(self, state: DerivationState) -> tuple[ElementRef, ...]:
        groups = {group.ref: group for group in state.groups}
        visible = visible_for(state, self.sutra_id)
        sounds = {v.ref: v.sound for v in visible}
        following = {left.ref: right.ref for left, right in zip(visible, visible[1:])}
        refs = []
        for link in state.attachments:
            base, suffix = groups[link.base], groups[link.affix]
            if (
                base.dhatupatha_entry is None
                or base.dhatupatha_entry.base_index != "01.1128"
                or suffix.pratyaya is None
                or suffix.pratyaya.aupadeshika != "सन्"
            ):
                continue
            left, right = state.visible_varnas(base), state.visible_varnas(suffix)
            if (
                left
                and right
                and sounds[left[0].ref] == "ब्"
                and sounds[left[-1].ref] == "ध्"
                and sounds[right[0].ref] == "स्"
                and following.get(left[-1].ref) == right[0].ref
            ):
                refs.append(left[0].ref)
        return tuple(refs)

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "The single-vowel base बध् ends in झष् and is followed by स् of सन्. Replace its initial ब् with भ्."
