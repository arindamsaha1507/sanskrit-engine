"""3.1.32 सनाद्यन्ता धातवः."""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef, VarnaGroup
from sutra import Sutra

SANADI = frozenset(
    {"सन्", "क्यच्", "काम्यच्", "क्यङ्", "क्यष्", "क्विप्", "णिच्", "यङ्", "यक्", "आय", "ईयङ्", "णिङ्"}
)


class SanadyantaDhatavah(Sutra):
    """Assign धातु to the base–सनादि affix community, preserving its components.

    सनादि identifies the affix series beginning at 3.1.5 and ending at 3.1.30.
    It includes णिच् introduced by 3.1.25. The धातु designation belongs to
    the whole community, not to the suffix alone. Nominal bases also qualify.
    """

    chapter, quarter, number = 3, 1, 32
    text = "सनाद्यन्ता धातवः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/3/3.1.32.htm"
    )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        groups = {g.ref: g for g in state.groups}
        combined = {g.components[-2:] for g in state.groups if g.components}
        refs = []
        for link in state.attachments:
            affix = groups[link.affix]
            if (link.base, link.affix) in combined or affix.pratyaya is None:
                continue
            parts = affix.pratyaya.introduced_by.split(".")
            if (
                len(parts) == 3
                and parts[:2] == ["3", "1"]
                and parts[2].isdigit()
                and 5 <= int(parts[2]) <= 30
                and affix.original_form in SANADI
                and any(f.name == "प्रत्यय" for f in state.designations_for(affix.ref))
            ):
                refs.append(link.affix)
        return (tuple(refs),) if refs else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        groups = {g.ref: g for g in state.groups}
        next_id = 1 + max(
            [v.ref.id for v in state.varnas] + [g.ref.id for g in state.groups]
        )
        additions = []
        facts = []
        for target in targets:
            link = next(a for a in state.attachments if a.affix == target)
            base, affix = groups[link.base], groups[target]
            members = set(base.members) | set(affix.members)
            group = VarnaGroup(
                ElementRef(next_id),
                tuple(v.ref for v in state.varnas if v.ref in members),
                base.original_form + " + " + affix.original_form,
                components=(base.ref, affix.ref),
            )
            next_id += 1
            additions.append(group)
            if not any(f.name == "सनादि" for f in state.designations_for(target)):
                facts.append(Designation(target, "सनादि", self.sutra_id))
            facts.append(Designation(group.ref, "धातु", self.sutra_id))
        return replace(
            state,
            groups=state.groups + tuple(additions),
            designations=state.designations + tuple(facts),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return (
            "The affix belongs to the सनादि series (3.1.5–3.1.30). "
            "The entire base plus सनादि affix receives धातु-संज्ञा; "
            "the original base and affix remain identifiable within it."
        )
