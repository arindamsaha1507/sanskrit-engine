"""6.1.9 सन्यङोः."""

from dataclasses import replace

from render import render_varnas
from step import DerivationState, Designation, ElementRef, Step, VarnaGroup
from sutra import SupportingSutra, Sutra
from sutras.adhyaya_01.pada_02.sutra_027 import UkaloJjhrasvaDirghaplutah


def san_abhyasas(state: DerivationState) -> tuple[tuple[VarnaGroup, VarnaGroup], ...]:
    """Return the अभ्यास and suffix of each reduplicated सन् community."""
    groups = {group.ref: group for group in state.groups}
    pairs = []
    for group in state.groups:
        if len(group.components) != 3:
            continue
        copy, _, suffix = (groups[ref] for ref in group.components)
        if (
            suffix.pratyaya is not None
            and suffix.pratyaya.aupadeshika == "सन्"
            and state.visible_varnas(suffix)
            and any(fact.name == "अभ्यास" for fact in state.designations_for(copy.ref))
        ):
            pairs.append((copy, suffix))
    return tuple(pairs)


class PurvoBhyasah(SupportingSutra):
    chapter, quarter, number = 6, 1, 4
    text = "पूर्वोऽभ्यासः"
    source_url = "https://ashtadhyayi-lite.github.io/sutra/6.1.4.html"
    description = "The first of the two portions produced by द्वित्व receives अभ्यास."


class Sanyangoh(Sutra):
    """Reduplicate a consonant-initial, single-vowel base with सन् or यङ्."""

    chapter, quarter, number = 6, 1, 9
    text = "सन्यङोः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/6/6.1.9.htm"
    )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        groups = {g.ref: g for g in state.groups}
        abhyasa = {f.bearer for f in state.designations if f.name == "अभ्यास"}
        targets = []
        for group in state.groups:
            if len(group.components) != 2 or group.ref in abhyasa:
                continue
            base, suffix = (groups[ref] for ref in group.components)
            if suffix.pratyaya is None or suffix.pratyaya.aupadeshika not in {
                "सन्",
                "यङ्",
            }:
                continue
            if not state.visible_varnas(suffix):
                continue
            if base.components or any(
                f.name == "उपदेश"
                for g in (base, suffix)
                for f in state.designations_for(g.ref)
            ):
                continue
            visible = state.visible_varnas(base)
            if (
                visible
                and visible[0].sound.endswith("्")
                and sum(
                    UkaloJjhrasvaDirghaplutah.classify(v.sound) is not None
                    for v in visible
                )
                == 1
            ):
                targets.append(group.ref)
        return (tuple(targets),) if targets else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        for ref in targets:
            parent = next(g for g in state.groups if g.ref == ref)
            base = next(g for g in state.groups if g.ref == parent.components[0])
            visible = state.visible_varnas(base)
            start = state.varnas.index(visible[0])
            next_id = 1 + max(
                [g.ref.id for g in state.groups] + [v.ref.id for v in state.varnas]
            )
            copies = tuple(
                replace(v, ref=ElementRef(next_id + i)) for i, v in enumerate(visible)
            )
            members = tuple(v.ref for v in copies)
            abhyasa = VarnaGroup(
                ElementRef(next_id + len(copies)), members, render_varnas(copies)
            )
            state = replace(
                state,
                varnas=(*state.varnas[:start], *copies, *state.varnas[start:]),
                groups=tuple(
                    replace(
                        g,
                        members=(*members, *g.members),
                        components=(abhyasa.ref, *g.components),
                    )
                    if g.ref == ref
                    else g
                    for g in state.groups
                )
                + (abhyasa,),
                designations=(
                    *state.designations,
                    Designation(abhyasa.ref, "अभ्यास", "6.1.4"),
                ),
            )
        return state

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "Double the root’s single-vowel portion in the सन् or यङ् form. The first copy receives अभ्यास under 6.1.4."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets), supporting_sutras=("6.1.1", "6.1.4")
        )
