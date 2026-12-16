"""6.4.48 अतो लोपः."""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef, Step, VarnaGroup
from sutra import Sutra


def has_final_vowel_lopa(state: DerivationState, base: VarnaGroup) -> bool:
    """Retain affix-conditioned अ or इ deletion for prior grading (1.1.57).

    Match this attachment's base, not a component inside a later सनाद्यन्त.
    """
    deleted = {
        f.bearer
        for f in state.designations
        if f.sutra in {"6.4.48", "6.4.51"} and f.name == "लोप"
    }
    return any(
        link.base == base.ref
        and link.base_final is not None
        and link.base_final.ref in deleted
        for link in state.attachments
    )


class AtoLopah(Sutra):
    """Elide short final अ present when the following affix was introduced.

    The attachment preserves that earlier ending; an अ exposed or created
    later is not sufficient. Long आ is outside the तपर scope.
    """

    chapter, quarter, number = 6, 4, 48
    text = "अतो लोपः"
    source_url = "https://ashtadhyayi-lite.github.io/sutra/6.4.48.html"

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        groups = {g.ref: g for g in state.groups}
        visible = state.visible_varnas()
        refs = []
        for link in state.attachments:
            if link.base_final is None or link.base_final.sound != "अ":
                continue
            base, affix = groups[link.base], groups[link.affix]
            if not any(f.name == "आर्धधातुक" for f in state.designations_for(affix.ref)):
                continue
            left, right = state.visible_varnas(base), state.visible_varnas(affix)
            if (
                left
                and right
                and left[-1].ref == link.base_final.ref
                and left[-1].sound == "अ"
                and visible.index(right[0]) == visible.index(left[-1]) + 1
            ):
                refs.append(left[-1].ref)
        return (tuple(dict.fromkeys(refs)),) if refs else ()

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
        return "The base ended in short अ when the following आर्धधातुक affix was introduced. Elide that final अ by 6.4.48. Its occurrence remains recorded; this is not इत्-lopa."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("1.1.57", "1.1.60", "1.1.70"),
            rule_explanations=(
                self.detail(
                    "आर्धधातुकोपदेशे limits the condition to the base at affix introduction. अत् specifies short अ. For preceding गुण/वृद्धि conditions, the affix-conditioned vowel deletion retains स्थानिवद्भाव under 1.1.57; it must not create a new eligible उपधा (e.g. कथ → कथि, not काथि)."
                ),
            ),
        )
