"""3.1.6 मान्बधदान्शान्भ्यो दीर्घश्चाभ्यासस्य."""

from dataclasses import replace

from step import DerivationState, ElementRef, Step
from sutras.adhyaya_03.pada_01.sutra_005 import LexicalSan
from sutras.adhyaya_06.pada_01.sutra_009 import san_abhyasas


class ManbadhadanShanbhyoDirghashcha(LexicalSan):
    """Add सन् in the named lexical senses and lengthen the अभ्यास इ to ई."""

    chapter, quarter, number = 3, 1, 6
    text = "मान्बधदान्शान्भ्यो दीर्घश्चाभ्यासस्य"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/3/3.1.6.htm"
    )
    senses = {
        "01.1127": "जिज्ञासायाम्",
        "01.1128": "वैरूप्ये",
        "01.1149": "आर्जवे",
        "01.1150": "निशाने",
    }

    def _lengthening_targets(self, state: DerivationState) -> tuple[ElementRef, ...]:
        return tuple(
            visible[-1].ref
            for copy, suffix in san_abhyasas(state)
            if suffix.pratyaya is not None
            and suffix.pratyaya.introduced_by == self.sutra_id
            and (visible := state.visible_varnas(copy))
            and visible[-1].sound == "इ"
        )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        refs = self._lengthening_targets(state)
        return self.introduction_targets(state) + ((refs,) if refs else ())

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if not targets or targets != self._lengthening_targets(state):
            return super().transform(state, targets)
        return replace(
            state,
            varnas=tuple(
                replace(v, sound="ई") if v.ref in targets else v for v in state.varnas
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        if before.attachments != after.attachments:
            return super().explain(before, after, targets)
        return "Lengthen the अभ्यास इ supplied by 7.4.79 to ई under 3.1.6."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        step = super().record(before, after, targets)
        return (
            replace(step, supporting_sutras=("6.1.4", "7.4.79"))
            if before.attachments == after.attachments
            else step
        )
