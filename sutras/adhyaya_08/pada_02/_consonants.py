"""Shared sound projection and explicit पद boundaries for 8.2 consonant rules."""

from dataclasses import replace
from typing import ClassVar

from pratyahara import adir_antyena_sah_eta
from step import DerivationState, ElementRef, Step, Varna
from sutra import Sutra
from sutras.adhyaya_08.pada_02.sutra_001 import PurvatraAsiddham

JHAL = frozenset(adir_antyena_sah_eta("झ्", "ल्")[0].sounds)
JHASH_ASPIRATES = frozenset(adir_antyena_sah_eta("झ्", "ष्")[0].sounds)


def visible_for(state: DerivationState, sutra_id: str) -> tuple[Varna, ...]:
    """Undo later sound substitutions in the earlier rule's read-only view."""
    result = []
    for varna in state.visible_varnas():
        sound = varna.sound
        for rule, previous in reversed(varna.sound_history):
            if PurvatraAsiddham.is_asiddha_for(sutra_id, rule):
                sound = previous
        result.append(replace(varna, sound=sound))
    return tuple(result)


def pada_ends(state: DerivationState) -> frozenset[ElementRef]:
    """Only an explicitly designated पद supplies a पदान्त boundary."""
    padas = {f.bearer for f in state.designations if f.name == "पद"}
    return frozenset(
        visible[-1].ref
        for group in state.groups
        if group.ref in padas and (visible := state.visible_varnas(group))
    )


class ConsonantSubstitution(Sutra):
    replacements: ClassVar[dict[str, str]]

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        refs = self.matches(state)
        return (refs,) if refs else ()

    def matches(self, state: DerivationState) -> tuple[ElementRef, ...]:
        raise NotImplementedError

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        sounds = {v.ref: v.sound for v in visible_for(state, self.sutra_id)}
        return replace(
            state,
            varnas=tuple(
                replace(v, sound=self.replacements[sounds[v.ref]])
                if v.ref in targets
                else v
                for v in state.varnas
            ),
        )

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("8.2.1", "1.1.50"),
        )


class BeforeJhalOrPadaEnd(ConsonantSubstitution):
    def matches(self, state: DerivationState) -> tuple[ElementRef, ...]:
        visible = visible_for(state, self.sutra_id)
        ends = pada_ends(state)
        # The झलि branch acts at term boundaries, not inside a taught cluster
        # such as उज्झ् or पिच्च्. Grouping retains those boundaries.
        term_ends = {
            part[-1].ref
            for group in state.groups
            if (part := state.visible_varnas(group))
        }
        refs = []
        for i, v in enumerate(visible):
            following = visible[i + 1].sound if i + 1 < len(visible) else None
            if v.sound not in self.replacements:
                continue
            # ञ् before a palatal is retained (काशिका on 8.2.30).
            if (
                v.sound == "ञ्"
                and following in {"च्", "छ्", "ज्", "झ्"}
                and v.ref not in ends
            ):
                continue
            if v.ref in ends or (v.ref in term_ends and following in JHAL):
                refs.append(v.ref)
        return tuple(refs)

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        ends = pada_ends(before)
        return (
            "; ".join(
                f"{v.sound} → {self.replacements[v.sound]}: "
                + (
                    "at the end of an explicitly designated पद"
                    if v.ref in ends
                    else "immediately before झल्"
                )
                for v in visible_for(before, self.sutra_id)
                if v.ref in targets
            )
            + "."
        )
