"""8.3.24 नश्चापदान्तस्य झलि.

See https://ashtadhyayi.com/sutraani/8/3/24.
"""

from dataclasses import replace

from step import BlockedApplication, DerivationState, ElementRef, Step, Varna
from sutra import Sutra
from sutras.adhyaya_01.pada_01.sutra_071 import AdirAntyenaSaheta
from sutras.adhyaya_08.pada_02.sutra_001 import PurvatraAsiddham

_JHAL = frozenset(AdirAntyenaSaheta.expand("झ्", "ल्")[0].sounds)


class NashchaApadantasyaJhali(Sutra):
    """A non-final न् or म् becomes अनुस्वार before a झल्."""

    chapter, quarter, number = 8, 3, 24
    text = "नश्चापदान्तस्य झलि"

    def _matches(self, state: DerivationState) -> dict[ElementRef, tuple[Varna, Varna]]:
        # A marked इत् is about to be elided, so it does not stand next to the न्.
        marked = {fact.bearer for fact in state.designations if fact.name == "इत्"}
        visible = tuple(v for v in state.visible_varnas() if v.ref not in marked)
        # Effects of later tripādī rules, such as 8.4.58, are asiddha here.
        unseen = {
            fact.bearer
            for fact in state.designations
            if PurvatraAsiddham.is_asiddha_for(self.sutra_id, fact.sutra)
        }
        return {
            varna.ref: (varna, following)
            for varna, following in zip(visible, visible[1:])
            if varna.sound in {"न्", "म्"}
            and varna.ref not in unseen
            and following.sound in _JHAL
        }

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        return tuple((ref,) for ref in self._matches(state))

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if len(targets) != 1 or targets[0] not in self._matches(state):
            return None
        return replace(
            state,
            varnas=tuple(
                replace(varna, sound="ं", nasalized=False)
                if varna.ref == targets[0]
                else varna
                for varna in state.varnas
            ),
        )

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        _, following = self._matches(before)[targets[0]]
        # Later rules of the tripādī are asiddha here, so they cannot first change
        # the same sound, as 8.4.40 and 8.4.41 would.
        return replace(
            super().record(before, after, targets),
            rule_explanations=(
                AdirAntyenaSaheta().membership(following.sound, "झल्", "झ्", "ल्"),
            ),
            blocked_applications=(
                BlockedApplication("8.4.40", targets),
                BlockedApplication("8.4.41", targets),
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        varna, following = self._matches(before)[targets[0]]
        return f"{varna.sound} is not final and precedes {following.sound}, a झल्."
