"""3.1.5 गुप्तिज्किद्भ्यः सन्."""

from typing import ClassVar

from pratyaya import Pratyaya
from step import DerivationState, ElementRef
from sutra import Sutra

SAN_SENSES = {
    "01.1125": "निन्दा",
    "01.1126": "क्षमा",
    "01.1148": "व्याधिप्रतीकार",
}


class LexicalSan(Sutra):
    """Introduce सन् for specified Dhātupāṭha entries."""

    introduces_pratyaya = True
    senses: ClassVar[dict[str, str]]

    def introduction_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        used = {link.base for link in state.attachments}
        refs = tuple(
            g.ref
            for g in state.groups
            if g.dhatupatha_entry is not None
            and g.dhatupatha_entry.base_index in self.senses
            and g.ref not in used
            and state.visible_varnas(g)
            and any(f.name == "धातु" for f in state.designations_for(g.ref))
        )
        return (refs,) if refs else ()

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        return self.introduction_targets(state)

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.introduction_targets(state):
            return None
        for target in targets:
            base = next(g for g in state.groups if g.ref == target)
            state = state.attach_pratyaya(
                base,
                Pratyaya(
                    "सन्", self.sutra_id, vibhakti=False, taddhita=False, dhatoh=False
                ),
            )
        return state

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        senses = ", ".join(
            self.senses[g.dhatupatha_entry.base_index]
            for g in before.groups
            if g.ref in targets and g.dhatupatha_entry is not None
        )
        return f"{self.sutra_id} adds सन् in the lexical sense ({senses})."


class GuptijkidbhyahSan(LexicalSan):
    """Introduce obligatory सन् for the three entries governed by 3.1.5."""

    chapter, quarter, number = 3, 1, 5
    text = "गुप्तिज्किद्भ्यः सन्"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/3/3.1.5.htm"
    )
    senses = SAN_SENSES
