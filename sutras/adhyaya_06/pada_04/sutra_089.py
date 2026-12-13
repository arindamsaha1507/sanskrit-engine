"""6.4.89 ऊदुपधाया गोहः."""

from dataclasses import replace

from step import BlockedApplication, DerivationState, ElementRef, Step
from sutra import Sutra
from sutras.adhyaya_07.pada_03.sutra_084 import guna_contexts
from sutras.adhyaya_07.pada_03.sutra_086 import PugantalaghupadhasyaCha


class UdupadhayaGohah(Sutra):
    """Lengthen the उ of गुह् before a vowel-initial affix that licenses guṇa."""

    chapter, quarter, number = 6, 4, 89
    text = "ऊदुपधाया गोहः"
    source_url = "https://sanskritvidya.com/panini/6/4/89"

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        guna = PugantalaghupadhasyaCha()
        refs = tuple(
            dict.fromkeys(
                vowel.ref
                for base, prohibited in guna_contexts(state, vowel_initial=True)
                if not prohibited
                and base.dhatupatha_entry is not None
                and base.dhatupatha_entry.base_index == "01.1043"
                for vowel in guna.candidates(state, base)
                if vowel.sound == "उ"
            )
        )
        return (refs,) if refs else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return replace(
            state,
            varnas=tuple(
                replace(varna, sound="ऊ") if varna.ref in targets else varna
                for varna in state.varnas
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "A vowel-initial प्रत्यय licenses गुण on the उपधा of गुह्. Apply the अपवाद 6.4.89 to lengthen उ to ऊ."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        step = super().record(before, after, targets)
        guna = PugantalaghupadhasyaCha().targets_by_prohibition(
            before, prohibited=False
        )
        return replace(
            step,
            supporting_sutras=("6.4.77",),
            blocked_applications=(
                BlockedApplication("7.3.86", guna, self.detail(step.reason)),
            ),
        )
