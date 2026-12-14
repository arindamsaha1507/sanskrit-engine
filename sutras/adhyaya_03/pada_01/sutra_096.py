"""3.1.96 तव्यत्तव्यानीयरः."""

from dataclasses import replace

from pratyaya import Pratyaya
from step import DerivationState, ElementRef, Step
from sutra import Sutra
from sutras.adhyaya_03.pada_01._krt_attachment import krt_attachment_targets


class Tavyattavyaniyarah(Sutra):
    """Introduce the selected तव्य affix after a dhātu in भाव or कर्म usage."""

    chapter, quarter, number = 3, 1, 96
    text = "तव्यत्तव्यानीयरः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/3/3.1.96.htm"
    )
    introduces_pratyaya = True

    def __init__(self, *, tavya: bool = False) -> None:
        self.tavya = tavya

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        return krt_attachment_targets(state) if self.tavya else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        for target in targets:
            base = next(group for group in state.groups if group.ref == target)
            state = state.attach_pratyaya(
                base,
                Pratyaya(
                    "तव्य", self.sutra_id, vibhakti=False, taddhita=False, dhatoh=True
                ),
            )
        return state

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "Introduce the selected तव्य affix after the prepared धातु."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("3.1.2", "3.1.91", "3.1.95", "3.4.70"),
        )
