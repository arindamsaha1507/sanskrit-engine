"""8.2.18 कृपो रो लः."""

from dataclasses import replace

from step import DerivationState, ElementRef, Step
from sutra import Sutra
from sutras.adhyaya_08.pada_02._consonants import visible_for

ASHTADHYAYI_EXCEPTION = "01.0875"
KRIP = frozenset({"01.0866", "10.0278", ASHTADHYAYI_EXCEPTION})
REPLACEMENTS = {"र्": "ल्", "ऋ": "ऌ"}


class KripoRoLah(Sutra):
    """In the designated कृप् roots, replace र् with ल् or ऋ with ऌ.

    The app includes कृप् कृपायां गतौ च (01.0875) as an exception,
    following the Ashtadhyayi.com forms for this variant of क्रप्.
    """

    chapter, quarter, number = 8, 2, 18
    text = "कृपो रो लः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/8/8.2.18.htm"
    )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        roots = {fact.bearer for fact in state.designations if fact.name == "धातु"}
        members = {
            ref
            for group in state.groups
            if group.ref in roots
            and group.dhatupatha_entry is not None
            and group.dhatupatha_entry.base_index in KRIP
            for ref in group.members
        }
        if not members:
            return ()
        refs = tuple(
            varna.ref
            for varna in visible_for(state, self.sutra_id)
            if varna.ref in members and varna.sound in REPLACEMENTS
        )
        return (refs,) if refs else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        substitutions = {
            v.ref: REPLACEMENTS[v.sound]
            for v in visible_for(state, self.sutra_id)
            if v.ref in targets
        }
        return replace(
            state,
            varnas=tuple(
                replace(v, sound=substitutions[v.ref]) if v.ref in substitutions else v
                for v in state.varnas
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        changes = ", ".join(
            f"{v.sound} → {REPLACEMENTS[v.sound]}"
            for v in visible_for(before, self.sutra_id)
            if v.ref in targets
        )
        explanation = (
            f"Apply लत्व to the रेफ of कृप्, whether separate or part of ऋ ({changes})."
        )
        if any(
            group.dhatupatha_entry is not None
            and group.dhatupatha_entry.base_index == ASHTADHYAYI_EXCEPTION
            and any(ref in targets for ref in group.members)
            for group in before.groups
        ):
            explanation += (
                " Exception for 01.0875 (कृपायां गतौ च). The app follows "
                "Ashtadhyayi.com in applying 8.2.18 to this variant of क्रप्."
            )
        return explanation

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets), supporting_sutras=("8.2.1",)
        )
