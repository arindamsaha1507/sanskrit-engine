"""7.2.116 अत उपधायाः."""

from dataclasses import replace

from step import DerivationState, ElementRef, Step, Varna, VarnaGroup
from sutras.adhyaya_07.pada_02.sutra_115 import AchoNniti


class AtaUpadhayah(AchoNniti):
    """Apply vṛddhi to अ in the उपधा position before ञित्/णित्.

    Only the penultimate sound is targeted. An इ/उ उपधा remains eligible
    for 7.3.86; this rule must not suppress guṇa on a different vowel.
    """

    chapter, quarter, number = 7, 2, 116
    text = "अत उपधायाः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/7/7.2.116.htm"
    )

    def candidates(self, state: DerivationState, base: VarnaGroup) -> tuple[Varna, ...]:
        visible = state.visible_varnas(base)
        if len(visible) >= 2 and visible[-2].sound == "अ":
            if not any(
                f.sutra == "6.4.92" for f in state.designations_for(visible[-2].ref)
            ):
                return (visible[-2],)
        return ()

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "A ञित्/णित् affix follows the base. Its उपधा is अ, so apply वृद्धि: अ → आ. Other vowels in the base are unchanged."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("7.2.115", "1.1.65", "1.1.1"),
        )
