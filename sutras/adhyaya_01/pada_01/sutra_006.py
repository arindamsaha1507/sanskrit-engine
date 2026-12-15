"""1.1.6 दीधीवेवीटाम्."""

from dataclasses import replace

from step import BlockedApplication, DerivationState, ElementRef, Step
from sutra import Sutra
from sutras.adhyaya_01.pada_01._grade import didhi_vevi_it_refs
from sutras.adhyaya_07.pada_02.sutra_114 import MrijerVriddhih
from sutras.adhyaya_07.pada_02.sutra_115 import AchoNniti
from sutras.adhyaya_07.pada_03.sutra_084 import Sarvadhatukardhadhatukayoh
from sutras.adhyaya_07.pada_03.sutra_086 import PugantalaghupadhasyaCha


class DidhiVevitam(Sutra):
    """Prohibit गुण and वृद्धि of इक् in दीधीङ्, वेवीङ् and the इट् augment."""

    chapter, quarter, number = 1, 1, 6
    text = "दीधीवेवीटाम्"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/1/1.1.6.htm"
    )

    def _blocks(self, state: DerivationState) -> tuple[BlockedApplication, ...]:
        protected = didhi_vevi_it_refs(state)
        if not protected:
            return ()
        return tuple(
            BlockedApplication(rule.sutra_id, refs)
            for rule in (
                MrijerVriddhih(),
                AchoNniti(),
                Sarvadhatukardhadhatukayoh(),
                PugantalaghupadhasyaCha(),
            )
            for refs in rule.find_targets(state)
            if protected.issuperset(refs)
        )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        return tuple(dict.fromkeys(block.targets for block in self._blocks(state)))

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        return state if targets in self.find_targets(state) else None

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("1.1.3",),
            blocked_applications=tuple(
                block for block in self._blocks(before) if block.targets == targets
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "1.1.6 prohibits गुण and वृद्धि on इक् in दीधीङ्, वेवीङ्, and the इट् augment."
