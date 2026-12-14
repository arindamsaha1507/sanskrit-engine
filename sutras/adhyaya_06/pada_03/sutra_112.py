"""6.3.112 सहिवहोरोदवर्णस्य."""

from dataclasses import replace

from step import DerivationState, ElementRef, Step
from sutra import Sutra
from sutras.adhyaya_07.pada_03.sutra_084 import substitute_vowels

AVARNA_TO_O: dict[str, tuple[str, ...]] = {"अ": ("ओ",), "आ": ("ओ",)}


class SahivahorOdAvarnasya(Sutra):
    """Substitute ओ for अ or आ of सह् or वह् before its elided ढ् or र्."""

    chapter, quarter, number = 6, 3, 112
    text = "सहिवहोरोदवर्णस्य"
    depends_on_tripadi = True
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/6/6.3.112.htm"
    )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        # The inherited ढ्रलोपे condition explicitly sees these Tripādī elisions.
        deleted = {
            fact.bearer
            for fact in state.designations
            if fact.name == "लोप" and fact.sutra in {"8.3.13", "8.3.14"}
        }
        if not deleted:
            return ()
        bases = []
        for group in state.groups:
            entry = group.dhatu_adesha or group.dhatupatha_entry
            if entry is not None and entry.dhatu in {"सह्", "वह्"}:
                bases.append(frozenset(group.members))
        if not bases:
            return ()
        visible = {v.ref for v in state.visible_varnas()}
        sequence = tuple(
            v
            for v in state.varnas
            if v.ref in visible or (v.lupta and v.ref in deleted)
        )
        refs = tuple(
            vowel.ref
            for vowel, elided in zip(sequence, sequence[1:])
            if vowel.ref in visible
            and vowel.sound in AVARNA_TO_O
            and elided.ref in deleted
            and elided.lupta
            and any(vowel.ref in base and elided.ref in base for base in bases)
        )
        return (refs,) if refs else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return substitute_vowels(state, targets, AVARNA_TO_O)

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return (
            "Substitute ओ for the अ or आ of सह् or वह् before the elided consonant. "
            "The required त्रिपादी लोप is आश्रयसिद्ध for this अपवाद to 6.3.111."
        )

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("6.3.111", "8.2.1"),
        )
