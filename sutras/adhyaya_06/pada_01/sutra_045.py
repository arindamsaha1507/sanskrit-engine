"""6.1.45 आदेच उपदेशेऽशिति."""

from dataclasses import replace

from step import DerivationState, ElementRef, Step
from sutra import Sutra
from sutras.adhyaya_01.pada_02.sutra_001 import affix_it_sounds
from sutras.adhyaya_06.pada_01.sutra_078 import ECH_SUBSTITUTES


class AdechaUpadesheShiti(Sutra):
    """Replace the taught final एच् of a root with आ in an अशित् context.

    In the app, wait for an attached प्रत्यय to establish the context. This
    lets root-only preparation retain the taught form and leaves शित् affixes
    free to select the original vowel.
    """

    chapter, quarter, number = 6, 1, 45
    text = "आदेच उपदेशेऽशिति"
    source_url = "https://ashtadhyayi-lite.github.io/sutra/6.1.45.html"

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        groups = {g.ref: g for g in state.groups}
        visible = state.visible_varnas()
        excluded = {
            f.bearer
            for f in state.designations
            if f.name in {"इत्", "उच्चारणार्थ", "निर्देशार्थ"}
        }
        for group in state.groups:
            if group.ref in excluded:
                excluded.update(group.members)
        targets = []
        for link in state.attachments:
            base, affix = groups[link.base], groups[link.affix]
            base_names = {f.name for f in state.designations_for(base.ref)}
            if base.components or "धातु" not in base_names or "उपदेश" in base_names:
                continue
            left, right = state.visible_varnas(base), state.visible_varnas(affix)
            if not left or not right or left[-1].sound not in ECH_SUBSTITUTES:
                continue
            if visible.index(right[0]) != visible.index(left[-1]) + 1:
                continue
            names = {f.name for f in state.designations_for(affix.ref)}
            if "प्रत्यय" not in names or names & {"उपदेश", "शित्"}:
                continue
            if "श्" in affix_it_sounds(state, affix):
                continue
            taught = DerivationState.from_forms(base.original_form).varnas
            # The initial occurrences have lower IDs than subsequent insertions.
            refs = sorted(base.members, key=lambda ref: ref.id)[: len(taught)]
            taught_final = next(
                (
                    (ref, v.sound)
                    for ref, v in zip(reversed(refs), reversed(taught))
                    if ref not in excluded
                ),
                None,
            )
            # The occurrence ID survives substitution. A later गुण vowel at
            # that position is not the एच् of the taught form (उपदेशे).
            if (
                taught_final == (left[-1].ref, left[-1].sound)
                and left[-1].grade_affix is None
            ):
                targets.append(left[-1].ref)
        return (tuple(dict.fromkeys(targets)),) if targets else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return replace(
            state,
            varnas=tuple(
                replace(v, sound="आ") if v.ref in targets else v for v in state.varnas
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        changes = ", ".join(f"{v.sound} → आ" for v in before.varnas if v.ref in targets)
        return f"The root has final एच् in its taught form after इत्-lopa. The attached प्रत्यय is अशित्, so substitute long आ ({changes})."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets), supporting_sutras=("1.3.8", "1.3.9")
        )
