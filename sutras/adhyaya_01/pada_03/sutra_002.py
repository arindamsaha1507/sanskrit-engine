"""1.3.2 उपदेशेऽजनुनासिक इत्.

See https://ashtadhyayi.com/sutraani/sk3.
"""

from collections.abc import Iterator

from dataclasses import replace
from step import DerivationState, ElementRef, Step, Varna, VarnaGroup
from sutras.adhyaya_01.pada_01.sutra_008 import MukhanasikavachanoNunasikah
from sutras.adhyaya_01.pada_01.sutra_071 import AdirAntyenaSaheta
from sutras.adhyaya_01.pada_03._it import SingleVarnaItSutra, upadesha_groups
from sutras.adhyaya_01.pada_03.varttika_ir_it import ir_endings

# The pratyāhāra supplies the basic vowels. Include their long counterparts
# for the current Varna model, which stores vowel quality and length together.
VOWELS = frozenset(AdirAntyenaSaheta.expand("अ", "च्")[0].sounds) | frozenset(
    ("आ", "ई", "ऊ", "ॠ", "ॡ")
)


class UpadesheAjanunasikaIt(SingleVarnaItSutra):
    """Assign इत् to a nasalized vowel occurrence in उपदेश."""

    chapter, quarter, number = 1, 3, 2
    text = "उपदेशेऽजनुनासिक इत्"

    def blocked_refs(self, state: DerivationState) -> set[ElementRef]:
        return {vowel for vowel, _ in ir_endings(state)}

    def candidates(self, state: DerivationState) -> Iterator[tuple[VarnaGroup, Varna]]:
        owner: dict[ElementRef, VarnaGroup] = {}
        non_root = {
            fact.bearer
            for fact in state.designations
            if fact.name in {"उच्चारणार्थ", "निर्देशार्थ"}
        }
        for taught_group in upadesha_groups(state):
            for member in taught_group.members:
                owner.setdefault(member, taught_group)
        for varna in state.varnas:
            group = owner.get(varna.ref)
            if (
                group is not None
                and varna.ref not in non_root
                and MukhanasikavachanoNunasikah.is_anunasika(varna)
                and varna.sound.removesuffix("३") in VOWELS
            ):
                yield group, varna

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        group, varna = self.matches(before)[targets[0]]
        vowel = varna.sound.removesuffix("३") + "ँ"
        if varna.sound.endswith("३"):
            vowel += "३"
        return f"उपदेश {group.original_form} contains the nasalized vowel {vowel}, which receives इत्."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        _, varna = self.matches(before)[targets[0]]
        return replace(
            super().record(before, after, targets),
            rule_explanations=(
                MukhanasikavachanoNunasikah().detail(
                    f"The candrabindu on {varna.sound} marks the vowel as अनुनासिक."
                ),
            ),
        )
