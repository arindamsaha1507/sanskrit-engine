"""3.1.28 गुपूधूपविच्छिपणिपनिभ्य आयः."""

from dataclasses import replace
from typing import ClassVar

from pratyaya import Pratyaya
from step import DerivationState, ElementRef, Step
from sutra import Sutra


class AyadiIntroduction(Sutra):
    """Introduce a lexical सनादि affix in the selected यत् branch."""

    introduces_pratyaya = True
    affix: ClassVar[str]
    root_indices: ClassVar[frozenset[str]]

    def __init__(self, *, selected: bool = False) -> None:
        self.selected = selected

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        if not self.selected:
            return ()
        used = {link.base for link in state.attachments}
        roots = {f.bearer for f in state.designations if f.name == "धातु"}
        pending = {f.bearer for f in state.designations if f.name == "उपदेश"}
        return tuple(
            (group.ref,)
            for group in state.groups
            if group.ref in roots
            and group.ref not in used | pending
            and group.dhatupatha_entry is not None
            and group.dhatu_adesha is None
            and group.dhatupatha_entry.base_index in self.root_indices
            and state.visible_varnas(group)
        )

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        base = next(group for group in state.groups if group.ref == targets[0])
        return state.attach_pratyaya(
            base,
            Pratyaya(
                self.affix, self.sutra_id, vibhakti=False, taddhita=False, dhatoh=True
            ),
        )

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets), supporting_sutras=("3.1.31",)
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return f"Introduce {self.affix} in the root's own sense. With an आर्धधातुक affix intended, take the optional branch under 3.1.31."


class GupadiAya(AyadiIntroduction):
    chapter, quarter, number = 3, 1, 28
    text = "गुपूधूपविच्छिपणिपनिभ्य आयः"
    source_url = "https://sanskritvidya.com/panini/3/1/28"
    affix = "आय"
    root_indices = frozenset({"01.0461", "01.0462", "06.0159", "01.0507", "01.0508"})

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        explanation = super().explain(before, after, targets)
        if any(
            g.ref in targets
            and g.dhatupatha_entry is not None
            and g.dhatupatha_entry.base_index == "01.0507"
            for g in before.groups
        ):
            explanation += " This branch reads पण् in the praise sense (स्तुतौ)."
        return explanation
