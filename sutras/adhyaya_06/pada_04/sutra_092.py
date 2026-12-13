"""6.4.92 मितां ह्रस्वः."""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef, Step
from sutra import Sutra

SHORT = {
    "आ": "अ",
    "ई": "इ",
    "ऊ": "उ",
    "ॠ": "ऋ",
    "ॡ": "ऌ",
    "ए": "इ",
    "ऐ": "इ",
    "ओ": "उ",
    "औ": "उ",
}


class MitamHrasvah(Sutra):
    """Shorten the उपधा of a मित् root that bears णिच्."""

    chapter, quarter, number = 6, 4, 92
    text = "मितां ह्रस्वः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/6/6.4.92.htm"
    )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        groups = {g.ref: g for g in state.groups}
        mit = {f.bearer for f in state.designations if f.name == "मित्"}
        if not mit:
            return ()
        visible = state.visible_varnas()
        targets = []
        for link in state.attachments:
            if link.base not in mit:
                continue
            base, affix = groups[link.base], groups[link.affix]
            if affix.pratyaya is None or affix.pratyaya.aupadeshika != "णिच्":
                continue
            names = {f.name for f in state.designations_for(affix.ref)}
            if "प्रत्यय" not in names or "उपदेश" in names:
                continue
            left, right = state.visible_varnas(base), state.visible_varnas(affix)
            if (
                len(left) >= 2
                and left[-2].sound in SHORT
                and right
                and visible.index(right[0]) == visible.index(left[-1]) + 1
            ):
                targets.append(left[-2].ref)
        return (tuple(dict.fromkeys(targets)),) if targets else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return replace(
            state,
            varnas=tuple(
                replace(v, sound=SHORT[v.sound]) if v.ref in targets else v
                for v in state.varnas
            ),
            designations=state.designations
            + tuple(Designation(ref, "ह्रस्व", self.sutra_id) for ref in targets),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        changes = ", ".join(
            f"{v.sound} → {SHORT[v.sound]}" for v in before.varnas if v.ref in targets
        )
        return f"Shorten the मित् root’s उपधा before its णिच् component ({changes})."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("1.1.48", "1.1.65"),
        )
