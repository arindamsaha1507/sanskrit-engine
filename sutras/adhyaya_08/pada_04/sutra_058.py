"""8.4.58 अनुस्वारस्य ययि परसवर्णः.

See https://ashtadhyayi.com/sutraani/8/4/58.
"""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef, Varna
from sutra import Sutra

_CLASS_NASALS = {
    **dict.fromkeys(("क्", "ख्", "ग्", "घ्", "ङ्"), "ङ्"),
    **dict.fromkeys(("च्", "छ्", "ज्", "झ्", "ञ्"), "ञ्"),
    **dict.fromkeys(("ट्", "ठ्", "ड्", "ढ्", "ण्"), "ण्"),
    **dict.fromkeys(("त्", "थ्", "द्", "ध्", "न्"), "न्"),
    **dict.fromkeys(("प्", "फ्", "ब्", "भ्", "म्"), "म्"),
}
# The savarṇa of a semivowel is its own nasalized form.
_SEMIVOWELS = frozenset(("य्", "व्", "ल्"))


class AnusvarasyaYayiParasavarnah(Sutra):
    """अनुस्वार becomes the सवर्ण of a following यय्."""

    chapter, quarter, number = 8, 4, 58
    text = "अनुस्वारस्य ययि परसवर्णः"

    def _matches(self, state: DerivationState) -> dict[ElementRef, tuple[Varna, Varna]]:
        # A marked इत् is about to be elided, so it does not follow the अनुस्वार.
        marked = {fact.bearer for fact in state.designations if fact.name == "इत्"}
        visible = tuple(v for v in state.visible_varnas() if v.ref not in marked)
        return {
            varna.ref: (varna, following)
            for varna, following in zip(visible, visible[1:])
            if varna.sound == "ं"
            and (following.sound in _CLASS_NASALS or following.sound in _SEMIVOWELS)
        }

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        return tuple((ref,) for ref in self._matches(state))

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        match = self._matches(state).get(targets[0]) if len(targets) == 1 else None
        if match is None:
            return None
        _, following = match
        sound = _CLASS_NASALS.get(following.sound, following.sound)
        return replace(
            state,
            varnas=tuple(
                replace(varna, sound=sound, nasalized=sound in _SEMIVOWELS)
                if varna.ref == targets[0]
                else varna
                for varna in state.varnas
            ),
            # Later in the tripādī, so 8.3.24 must not act on this result again.
            designations=(
                *state.designations,
                Designation(targets[0], "परसवर्ण", self.sutra_id),
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        _, following = self._matches(before)[targets[0]]
        result = next(v for v in after.varnas if v.ref == targets[0])
        return (
            f"अनुस्वार precedes {following.sound}, a यय्, so it becomes its "
            f"सवर्ण {result.sound}."
        )
