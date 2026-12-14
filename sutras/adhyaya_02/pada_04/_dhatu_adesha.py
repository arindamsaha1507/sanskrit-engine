"""Whole-root substitutions in an आर्धधातुक context."""

from dataclasses import replace
from typing import ClassVar

from dhatupatha import Dhatu, find_dhatus
from step import DerivationState, Designation, ElementRef, Step, VarnaGroup
from sutra import Sutra
from sutras.adhyaya_02.pada_04.sutra_035 import Ardhadhatuke
from sutras.adhyaya_03.pada_04._dhatu_affixes import sarvadhatuka_kind


class DhatuAdesha(Sutra):
    source_index: ClassVar[str]
    substitute_index: ClassVar[str]

    def __init__(self, *, intended_affix: str | None = None) -> None:
        self.intended_affix = intended_affix

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        groups = {group.ref: group for group in state.groups}
        attached = {link.base for link in state.attachments}
        prepared = {
            fact.bearer for fact in state.designations if fact.name == "धातु"
        } - {fact.bearer for fact in state.designations if fact.name == "उपदेश"}
        ardhadhatuka = {
            link.base
            for link in state.attachments
            if state.visible_varnas(groups[link.affix])
            and "उपदेश"
            not in (names := {f.name for f in state.designations_for(link.affix)})
            and (
                "आर्धधातुक" in names
                or (
                    "प्रत्यय" in names
                    and sarvadhatuka_kind(state, groups[link.affix]) is False
                )
            )
        }
        refs = tuple(
            base.ref
            for base in state.groups
            if base.dhatupatha_entry is not None
            and base.dhatupatha_entry.base_index == self.source_index
            and base.dhatu_adesha is None
            and state.visible_varnas(base)
            and base.ref in prepared
            and (
                base.ref in ardhadhatuka
                or (self.intended_affix and base.ref not in attached)
            )
        )
        return (refs,) if refs else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        substitute = self.substitute()
        for ref in targets:
            base = next(group for group in state.groups if group.ref == ref)
            state = self._substitute(state, base, substitute)
        return state

    def substitute(self) -> Dhatu:
        return find_dhatus(self.substitute_index)[0]

    def _substitute(
        self, state: DerivationState, base: VarnaGroup, substitute: Dhatu
    ) -> DerivationState:
        old = set(base.members)
        first = next(i for i, v in enumerate(state.varnas) if v.ref in old)
        next_id = 1 + max(
            [v.ref.id for v in state.varnas] + [g.ref.id for g in state.groups]
        )
        new_varnas = tuple(
            replace(v, ref=ElementRef(next_id + i))
            for i, v in enumerate(DerivationState.from_forms(substitute).varnas)
        )
        new_members = tuple(v.ref for v in new_varnas)
        groups = []
        for group in state.groups:
            if old <= set(group.members):
                index = group.members.index(base.members[0])
                group = replace(
                    group,
                    members=(
                        *group.members[:index],
                        *new_members,
                        *(r for r in group.members[index:] if r not in old),
                    ),
                )
            if group.ref == base.ref:
                group = replace(group, dhatu_adesha=substitute)
            groups.append(group)
        return replace(
            state,
            varnas=(
                *state.varnas[:first],
                *new_varnas,
                *(v for v in state.varnas[first:] if v.ref not in old),
            ),
            groups=tuple(groups),
            designations=(
                *(fact for fact in state.designations if fact.bearer not in old),
                Designation(base.ref, "आदेश", self.sutra_id),
                Designation(base.ref, "उपदेश", self.sutra_id),
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        base = next(group for group in after.groups if group.ref == targets[0])
        assert base.dhatu_adesha is not None and base.dhatupatha_entry is not None
        substitution = f"Replace {base.dhatupatha_entry.dhatu} with the उपदेश {base.dhatu_adesha.aupadeshika}."
        attached = {link.base for link in before.attachments}
        if self.intended_affix and attached.isdisjoint(targets):
            return f"{self.intended_affix} is intended (आर्धधातुकविवक्षा). {substitution} Then attach {self.intended_affix}."
        return f"The attached प्रत्यय is आर्धधातुक. {substitution}"

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("2.4.35",),
            rule_explanations=(
                Ardhadhatuke().detail(
                    "In the Nyāsa’s example भव्यम्, अस् first becomes भू under 2.4.52. "
                    "The vowel-final substitute licenses यत् under 3.1.97 अचो यत्. "
                    "Choosing from consonant-final अस् first would select ण्यत् under "
                    "3.1.124 ऋहलोर्ण्यत् and give भाव्यम् in this derivation."
                ),
            ),
        )
