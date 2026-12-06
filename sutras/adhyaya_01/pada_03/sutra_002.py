"""1.3.2 उपदेशेऽजनुनासिक इत्.

See https://ashtadhyayi.com/sutraani/sk3.
"""

from dataclasses import replace

from pratyahara import adir_antyena_sah_eta
from step import DerivationState, Designation, ElementRef, VarnaGroup
from sutra import Sutra

# The pratyāhāra supplies the basic vowels. Include their long counterparts
# for the current Varna model, which stores vowel quality and length together.
_VOWELS = frozenset(adir_antyena_sah_eta("अ", "च्")[0].sounds) | frozenset(
    ("आ", "ई", "ऊ", "ॠ", "ॡ")
)


class UpadesheAjanunasikaIt(Sutra):
    """Assign इत् to a nasalized vowel occurrence in उपदेश."""

    chapter, quarter, number = 1, 3, 2
    text = "उपदेशेऽजनुनासिक इत्"

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        taught_members = {
            member for group in self._taught_groups(state) for member in group.members
        }
        existing_it = {fact.bearer for fact in state.designations if fact.name == "इत्"}
        return tuple(
            (varna.ref,)
            for varna in state.visible_varnas()
            if varna.ref in taught_members
            and varna.nasalized
            and varna.sound.removesuffix("३") in _VOWELS
            and varna.ref not in existing_it
        )

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        (target,) = targets
        fact = Designation(target, "इत्", self.sutra_id)
        return replace(state, designations=state.designations + (fact,))

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        (target,) = targets
        varna = next(varna for varna in before.varnas if varna.ref == target)
        group = next(
            group for group in self._taught_groups(before) if target in group.members
        )
        vowel = varna.sound.removesuffix("३") + "ँ"
        if varna.sound.endswith("३"):
            vowel += "३"
        return f"उपदेश {group.original_form} contains the nasalized vowel {vowel}, which receives इत्."

    @staticmethod
    def _taught_groups(state: DerivationState) -> tuple[VarnaGroup, ...]:
        taught_refs = {
            fact.bearer for fact in state.designations if fact.name == "उपदेश"
        }
        return tuple(group for group in state.groups if group.ref in taught_refs)
