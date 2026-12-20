"""7.2.115 अचो ञ्णिति."""

from dataclasses import replace

from step import (
    BlockedApplication,
    DerivationState,
    ElementRef,
    Step,
    Varna,
    VarnaGroup,
)
from sutra import Sutra
from sutras.adhyaya_01.pada_01._grade import grade_target_groups
from sutras.adhyaya_06.pada_04.sutra_048 import has_final_vowel_lopa
from sutras.adhyaya_01.pada_01.sutra_070 import TaparasTatkalasya
from sutras.adhyaya_01.pada_01.sutra_001 import VriddhirAdaich
from sutras.adhyaya_01.pada_01.sutra_003 import IK_VRIDDHI
from sutras.adhyaya_07.pada_03.sutra_084 import (
    Sarvadhatukardhadhatukayoh,
    substitute_vowels,
    grade_affix_causes,
)
from sutras.adhyaya_07.pada_03.sutra_086 import PugantalaghupadhasyaCha

# अच् is explicit here: do not limit 7.2.115 to the implicit इक् scope.
VRIDDHI = {**IK_VRIDDHI, "अ": ("आ",), "ए": ("ऐ",), "ओ": ("औ",)}


def nnit_bases(state: DerivationState) -> tuple[VarnaGroup, ...]:
    """Identify attached ञित्/णित् by retained इत् facts or explicit designations."""
    groups = {g.ref: g for g in state.groups}
    varnas = {v.ref: v for v in state.varnas}
    marked = {f.bearer for f in state.designations if f.name == "इत्"}
    visible = state.visible_varnas()
    bases = []
    for link in state.attachments:
        base, affix = groups[link.base], groups[link.affix]
        if has_final_vowel_lopa(state, base):
            continue
        names = {f.name for f in state.designations_for(affix.ref)}
        markers = {varnas[r].sound for r in affix.members if r in marked}
        if "प्रत्यय" not in names or not (
            markers.intersection({"ञ्", "ण्"}) or names.intersection({"ञित्", "णित्"})
        ):
            continue
        base_visible, affix_visible = (
            state.visible_varnas(base),
            state.visible_varnas(affix),
        )
        if (
            base_visible
            and affix_visible
            and visible.index(affix_visible[0]) == visible.index(base_visible[-1]) + 1
        ):
            bases.append(base)
    return tuple(bases)


class AchoNniti(Sutra):
    """Apply vṛddhi to the final vowel before a ञित् or णित् affix.

    This is an अपवाद to 7.3.84: explicit blocking takes priority over the
    later guṇa rule. The condition is ञित्/णित्, not सार्वधातुक/आर्धधातुक,
    so nominal affixes can qualify too. Already-vṛddhi vowels need no change.
    """

    chapter, quarter, number = 7, 2, 115
    text = "अचो ञ्णिति"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/7/7.2.115.htm"
    )

    def candidates(self, state: DerivationState, base: VarnaGroup) -> tuple[Varna, ...]:
        visible = state.visible_varnas(base)
        return visible[-1:] if visible and visible[-1].sound in VRIDDHI else ()

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        refs = tuple(
            dict.fromkeys(
                v.ref
                for base in nnit_bases(state)
                for v in self.candidates(state, base)
            )
        )
        return grade_target_groups(state, refs)

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return substitute_vowels(
            state,
            targets,
            VRIDDHI,
            grade_affixes=grade_affix_causes(state, nnit_bases(state)),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        changes = ", ".join(
            v.sound + " → " + "".join(VRIDDHI[v.sound])
            for v in before.varnas
            if v.ref in targets
        )
        return f"A ञित्/णित् affix follows the vowel-final base. Apply वृद्धि: {changes}. This अपवाद takes precedence over competing गुण."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        explanation = self.detail(
            "The specific ञित्/णित् वृद्धि rule is an अपवाद and blocks competing गुण on the same vowel, irrespective of textual order."
        )
        blocks = tuple(
            BlockedApplication(step.sutra, step.targets, explanation)
            for rule in (Sarvadhatukardhadhatukayoh(), PugantalaghupadhasyaCha())
            for step in rule.apply(before)
            if set(targets).intersection(step.targets)
        )
        return replace(
            super().record(before, after, targets),
            blocked_applications=blocks,
            supporting_sutras=("1.1.1", "1.1.51"),
            rule_explanations=(
                VriddhirAdaich().detail(VriddhirAdaich.description),
                TaparasTatkalasya().detail(TaparasTatkalasya.description),
            ),
        )
