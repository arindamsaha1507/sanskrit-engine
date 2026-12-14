"""1.2.46 कृत्तद्धितसमासाश्च."""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef, VarnaGroup
from sutra import Sutra


class KrittaddhitaSamasashcha(Sutra):
    """Assign प्रातिपदिक to कृदन्त and तद्धितान्त forms and established compounds.

    Affix endings are read from recorded attachments. The designation belongs
    to the base–affix group or the समास group as a whole.
    """

    chapter, quarter, number = 1, 2, 46
    text = "कृत्तद्धितसमासाश्च"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/1/1.2.46.htm"
    )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        stems = {fact.bearer for fact in state.designations if fact.name == "प्रातिपदिक"}
        endings = {
            fact.bearer for fact in state.designations if fact.name in {"कृत्", "तद्धित"}
        }
        compounds = {fact.bearer for fact in state.designations if fact.name == "समास"}
        covered = {
            group.components for group in state.groups if group.ref in stems | compounds
        }
        return tuple(
            (link.base, link.affix)
            for link in state.attachments
            if link.affix in endings and (link.base, link.affix) not in covered
        ) + tuple(
            (group.ref,) for group in state.groups if group.ref in compounds - stems
        )

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        if len(targets) == 1:
            bearer = targets[0]
        else:
            group = next((g for g in state.groups if g.components == targets), None)
            if group is None:
                groups = {g.ref: g for g in state.groups}
                base, affix = (groups[ref] for ref in targets)
                members = set(base.members) | set(affix.members)
                next_id = 1 + max(
                    [v.ref.id for v in state.varnas] + [g.ref.id for g in state.groups]
                )
                group = VarnaGroup(
                    ElementRef(next_id),
                    tuple(v.ref for v in state.varnas if v.ref in members),
                    f"{base.original_form} + {affix.original_form}",
                    components=targets,
                )
                state = replace(state, groups=(*state.groups, group))
            bearer = group.ref
        return replace(
            state,
            designations=(
                *state.designations,
                Designation(bearer, "प्रातिपदिक", self.sutra_id),
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        if len(targets) == 1:
            return "The whole समास receives प्रातिपदिक-संज्ञा."
        ending = next(
            fact
            for fact in before.designations_for(targets[1])
            if fact.name in {"कृत्", "तद्धित"}
        )
        kind = "कृदन्त" if ending.name == "कृत्" else "तद्धितान्त"
        origin = (
            f"The affix carries the {ending.name} designation from {ending.sutra}."
            if ending.sutra != "0.0.0"
            else f"The affix is supplied as {ending.name}."
        )
        return f"{origin} The whole {kind} base–affix form receives प्रातिपदिक-संज्ञा."
