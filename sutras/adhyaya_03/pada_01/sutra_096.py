"""3.1.96 तव्यत्तव्यानीयरः."""

from dataclasses import replace
from typing import Literal

from pratyaya import Pratyaya
from step import DerivationState, ElementRef, Step
from sutra import Sutra
from sutras.adhyaya_03.pada_01._krt_attachment import krt_attachment_targets
from sutras.adhyaya_06.pada_01.sutra_185 import TitSvaritam
from sutras.adhyaya_06.pada_01.sutra_217 import UpottamamRiti


TavyaAffix = Literal["तव्य", "तव्यत्"]
TavyaHeadingChoice = TavyaAffix | Literal["अनीयर्"]
KrtyaAffix = TavyaHeadingChoice | Literal["यत्"]


class TavyaHeadingAffix(Sutra):
    """Attach a कृत्य affix under 3.1.96 and its vārttikas."""

    chapter, quarter, number = 3, 1, 96
    text = "तव्यत्तव्यानीयरः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/3/3.1.96.htm"
    )
    introduces_pratyaya = True
    varttika_parent = "3.1.96"

    def __init__(self, *, affix: KrtyaAffix | Literal["केलिमर्"] | None = None) -> None:
        self.affix = affix

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        return krt_attachment_targets(state) if self.affix is not None else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if self.affix is None or targets not in self.find_targets(state):
            return None
        return self._attach(state, targets, self.affix)

    def _attach(
        self, state: DerivationState, targets: tuple[ElementRef, ...], affix: str
    ) -> DerivationState:
        for target in targets:
            base = next(group for group in state.groups if group.ref == target)
            state = state.attach_pratyaya(
                base,
                Pratyaya(
                    affix,
                    self.sutra_id,
                    vibhakti=False,
                    taddhita=False,
                    dhatoh=True,
                    under_sutra=(
                        self.varttika_parent
                        if self.sutra_id.startswith("varttika.")
                        else None
                    ),
                ),
            )
        return state

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return f"Introduce the selected {self.affix} affix after the prepared धातु."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        step = replace(
            super().record(before, after, targets),
            supporting_sutras=self.supporting_rules(),
        )
        if self.affix == "तव्यत्":
            return replace(
                step,
                supporting_sutras=(*step.supporting_sutras, "6.1.185"),
                rule_explanations=(
                    TitSvaritam().detail(
                        "The final त् of तव्यत् licenses स्वरित even after 1.3.9 removes it from the visible stem."
                    ),
                ),
            )
        if self.affix == "अनीयर्":
            return replace(
                step,
                supporting_sutras=(*step.supporting_sutras, "6.1.217"),
                rule_explanations=(
                    UpottamamRiti().detail(
                        "The final र् is इत् and licenses penultimate उदात्त after 1.3.9 elides it."
                    ),
                ),
            )
        return step

    def supporting_rules(self) -> tuple[str, ...]:
        return ("3.1.2", "3.1.91", "3.1.95", "3.4.70")


class Tavyattavyaniyarah(TavyaHeadingAffix):
    """Introduce तव्य, तव्यत् or अनीयर् after a dhātu in भाव or कर्म usage."""

    def __init__(self, *, affix: TavyaHeadingChoice | None = None) -> None:
        super().__init__(affix=affix)
