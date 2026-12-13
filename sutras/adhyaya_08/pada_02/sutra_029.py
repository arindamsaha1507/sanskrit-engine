"""8.2.29 स्कोः संयोगाद्योरन्ते च."""

from dataclasses import replace

from pratyahara import adir_antyena_sah_eta
from step import DerivationState, Designation, ElementRef, Step
from sutra import Sutra
from sutras.adhyaya_08.pada_02._consonants import JHAL, pada_ends, visible_for

HAL = frozenset(adir_antyena_sah_eta("ह्", "ल्")[0].sounds)


class SkohSamyogadyorAnteCha(Sutra):
    """Elide initial स् or क् in a cluster before झल् or at पदान्त."""

    chapter, quarter, number = 8, 2, 29
    text = "स्कोः संयोगाद्योरन्ते च"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/8/8.2.29.htm"
    )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        removed = {
            fact.bearer
            for fact in state.designations
            if fact.name == "लोप" and fact.sutra == self.sutra_id
        }
        # Keep the original cluster onset in this rule's view so an exposed
        # second consonant does not become another target on the next pass.
        view = (
            replace(
                state,
                varnas=tuple(
                    replace(v, lupta=False) if v.ref in removed else v
                    for v in state.varnas
                ),
            )
            if removed
            else state
        )
        visible = visible_for(view, self.sutra_id)
        positions = {v.ref: i for i, v in enumerate(visible)}
        ends = pada_ends(view)
        refs: dict[ElementRef, None] = {}
        for group in state.groups:
            members = set(group.members)
            end = max(
                (positions[ref] for ref in members if ref in positions), default=-1
            )
            if end < 1 or visible[end].sound not in HAL:
                continue
            if visible[end].ref not in ends and (
                end + 1 == len(visible) or visible[end + 1].sound not in JHAL
            ):
                continue
            start = end
            while (
                start > 0
                and visible[start - 1].ref in members
                and visible[start - 1].sound in HAL
            ):
                start -= 1
            first = visible[start]
            if start < end and first.sound in {"स्", "क्"} and first.ref not in removed:
                refs[first.ref] = None
        return (tuple(refs),) if refs else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return replace(
            state,
            varnas=tuple(
                replace(v, lupta=True) if v.ref in targets else v for v in state.varnas
            ),
            designations=state.designations
            + tuple(Designation(ref, "लोप", self.sutra_id) for ref in targets),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "Elide the स् or क् that begins a consonant cluster before झल् or at पदान्त."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("1.1.60", "8.2.1"),
        )
