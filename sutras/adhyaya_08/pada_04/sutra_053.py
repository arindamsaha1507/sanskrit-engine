"""8.4.53 झलां जश् झशि.

See https://ashtadhyayi.com/sutraani/8/4/53.
"""

from dataclasses import replace

from step import DerivationState, ElementRef, Step, Varna
from sutra import Sutra
from sutras.adhyaya_01.pada_01.sutra_050 import SthaneNtaratamah
from sutras.adhyaya_01.pada_01.sutra_071 import AdirAntyenaSaheta

_JHASH = frozenset(AdirAntyenaSaheta.expand("झ्", "श्")[0].sounds)

# Each झल् goes to the जश् of its own sthana (1.1.50), the nearest in quality.
_JASH = {
    **dict.fromkeys(("क्", "ख्", "घ्", "ह्"), "ग्"),
    **dict.fromkeys(("च्", "छ्", "झ्", "श्"), "ज्"),
    **dict.fromkeys(("ट्", "ठ्", "ढ्", "ष्"), "ड्"),
    **dict.fromkeys(("त्", "थ्", "ध्", "स्"), "द्"),
    **dict.fromkeys(("प्", "फ्", "भ्"), "ब्"),
}


class JhalamJashJhashi(Sutra):
    """A झल् becomes the जश् of its own sthana before a झश्."""

    chapter, quarter, number = 8, 4, 53
    text = "झलां जश् झशि"

    def _matches(self, state: DerivationState) -> dict[ElementRef, tuple[Varna, Varna]]:
        visible = state.visible_varnas()
        return {
            varna.ref: (varna, following)
            for varna, following in zip(visible, visible[1:])
            if varna.sound in _JASH and following.sound in _JHASH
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
                replace(varna, sound=_JASH[varna.sound])
                if varna.ref == targets[0]
                else varna
                for varna in state.varnas
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        varna, following = self._matches(before)[targets[0]]
        return (
            f"{varna.sound} is a झल् before {following.sound}, a झश्, so it becomes "
            f"{_JASH[varna.sound]}."
        )

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        varna, following = self._matches(before)[targets[0]]
        substitute = _JASH[varna.sound]
        pratyahara = AdirAntyenaSaheta()
        return replace(
            super().record(before, after, targets),
            rule_explanations=(
                pratyahara.membership(varna.sound, "झल्", "झ्", "ल्"),
                pratyahara.membership(following.sound, "झश्", "झ्", "श्"),
                pratyahara.membership(substitute, "जश्", "ज्", "श्"),
                SthaneNtaratamah().detail(
                    f"Among the permitted जश् substitutes, {substitute} retains "
                    f"the original {varna.sound}'s place of articulation."
                ),
            ),
        )
