"""3.1.97 अचो यत्."""

from step import DerivationState, ElementRef, VarnaGroup
from sutras.adhyaya_01.pada_03.sutra_002 import VOWELS
from sutras.adhyaya_03.pada_01._krt_attachment import krt_attachment_targets
from sutras.adhyaya_03.pada_01.sutra_096 import TavyaHeadingAffix


class AchoYat(TavyaHeadingAffix):
    """Introduce the selected यत् after a prepared vowel-final धातु."""

    chapter, quarter, number = 3, 1, 97
    text = "अचो यत्"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/3/3.1.97.htm"
    )

    def __init__(self, *, selected: bool = False) -> None:
        super().__init__()
        self.affix = "यत्" if selected else None

    def eligible(self, state: DerivationState, group: VarnaGroup) -> bool:
        # ऋवर्ण endings take ण्यत् under 3.1.124, outside this selection.
        return state.visible_varnas(group)[-1].sound in VOWELS - {"ऋ", "ॠ"}

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        if self.affix is None:
            return ()
        groups = {group.ref: group for group in state.groups}
        refs = tuple(
            ref
            for targets in krt_attachment_targets(state)
            for ref in targets
            if self.eligible(state, groups[ref])
        )
        return (refs,) if refs else ()
