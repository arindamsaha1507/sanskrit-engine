"""7.2.35 आर्धधातुकस्येड् वलादेः."""

from dataclasses import replace

from pratyahara import adir_antyena_sah_eta
from step import DerivationState, ElementRef, Step, VarnaGroup
from sutra import Sutra
from sutras.adhyaya_01.pada_01.sutra_046 import AdyantauTakitau

VAL = frozenset(adir_antyena_sah_eta("व्", "ल्")[0].sounds)


class ArdhadhatukasyaIdValadeh(Sutra):
    """Add the visible इ of टित् इट् to a prepared वल्-initial affix."""

    chapter, quarter, number = 7, 2, 35
    text = "आर्धधातुकस्येड् वलादेः"
    source_url = "https://ashtadhyayi-lite.github.io/sutra/7.2.35.html"

    def matches(self, state: DerivationState) -> dict[ElementRef, VarnaGroup]:
        groups = {g.ref: g for g in state.groups}
        augmented = {f.bearer for f in state.designations if f.name == "इट्"}
        merged = {f.bearer for f in state.designations if f.name == "एकादेश"}
        visible = state.visible_varnas()
        matches = {}
        for link in state.attachments:
            base, affix = groups[link.base], groups[link.affix]
            names = {f.name for f in state.designations_for(affix.ref)}
            if (
                not {"प्रत्यय", "आर्धधातुक"} <= names
                or "उपदेश" in names
                or augmented.intersection(affix.members)
                # A merged first vowel still determines whether the affix is वलादि.
                or (affix.members and affix.members[0] in merged)
            ):
                continue
            left, right = state.visible_varnas(base), state.visible_varnas(affix)
            if (
                left
                and right
                and right[0].sound in VAL
                and visible.index(right[0]) == visible.index(left[-1]) + 1
            ):
                matches[affix.ref] = base
        return matches

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        return tuple((ref,) for ref in self.matches(state))

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        affix = next(g for g in state.groups if g.ref == targets[0])
        return AdyantauTakitau.place_tit(
            state, state.visible_varnas(affix)[0], "इ", "इट्", self.sutra_id
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        affix = next(g for g in before.groups if g.ref == targets[0])
        return f"{affix.original_form} is आर्धधातुक and begins with वल् after इत्-lopa. Prefix इट्: its visible इ becomes part of the affix."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("1.1.46", "1.3.3", "1.3.9"),
            rule_explanations=(
                AdyantauTakitau().detail(
                    "Final ट् of इट् is इत् by 1.3.3 and elides by 1.3.9. As a टित् augment, its retained इ is placed at the beginning of the affix by 1.1.46."
                ),
            ),
        )
