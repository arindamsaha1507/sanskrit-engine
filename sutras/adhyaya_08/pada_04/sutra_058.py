"""8.4.58 अनुस्वारस्य ययि परसवर्णः.

See https://ashtadhyayi.com/sutraani/8/4/58.
"""

from dataclasses import replace

from render import varna_text

from step import DerivationState, Designation, ElementRef, Step, Varna
from sutra import Sutra
from sutras.adhyaya_01.pada_01.sutra_009 import TulyasyaprayatnamSavarnam
from sutras.adhyaya_01.pada_01.sutra_050 import SthaneNtaratamah
from sutras.adhyaya_01.pada_01.sutra_071 import AdirAntyenaSaheta

_CLASS_NASALS = {
    sound: varga[-1]
    for varga in TulyasyaprayatnamSavarnam.stop_vargas
    for sound in varga
}
# These यय् semivowels have a nasalized counterpart.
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
            # Records this later tripādī effect, which earlier rules cannot see.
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
        substitute = varna_text(result)
        return (
            f"अनुस्वार precedes {following.sound}, a यय्, so it becomes its "
            f"सवर्ण {substitute}."
        )

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        _, following = self._matches(before)[targets[0]]
        sound = following.sound
        nasal = _CLASS_NASALS.get(sound)
        if nasal is None:
            savarna = f"The nasalized {sound} keeps the place and effort of {sound}."
            nearest = f"The nasalized {sound} also preserves the अनुस्वार's nasality."
        else:
            savarna = (
                f"{sound} and {nasal} share a varga, hence their place of "
                "articulation and internal effort."
            )
            nearest = (
                f"{nasal} is the nasal of that varga and preserves "
                "the original अनुस्वार's nasality."
            )
        return replace(
            super().record(before, after, targets),
            rule_explanations=(
                AdirAntyenaSaheta().membership(sound, "यय्", "य्", "य्"),
                TulyasyaprayatnamSavarnam().detail(savarna),
                SthaneNtaratamah().detail(nearest),
            ),
        )
