"""7.3.84 सार्वधातुकार्धधातुकयोः."""

from dataclasses import replace

from step import DerivationState, ElementRef, Step, Varna, VarnaGroup
from sutra import Sutra
from sutras.adhyaya_06.pada_04.sutra_048 import has_final_a_lopa
from sutras.adhyaya_01.pada_01.sutra_070 import TaparasTatkalasya

from sutras.adhyaya_01.pada_01.sutra_002 import Adengunah
from sutras.adhyaya_01.pada_01.sutra_003 import IK_GUNA as GUNA, IkoGunavriddhi


def eligible_bases(state: DerivationState) -> tuple[VarnaGroup, ...]:
    """Use explicit attachments and affix designations, retaining hidden इत्."""
    groups = {g.ref: g for g in state.groups}
    varnas = {v.ref: v for v in state.varnas}
    marked = {f.bearer for f in state.designations if f.name == "इत्"}
    eligible = []
    for link in state.attachments:
        base, affix = groups[link.base], groups[link.affix]
        if has_final_a_lopa(state, base):
            continue
        names = {f.name for f in state.designations_for(affix.ref)}
        if not names.intersection({"सार्वधातुक", "आर्धधातुक"}):
            continue
        if not state.visible_varnas(affix):
            continue  # Pratyaya-lakṣaṇa after whole-affix lopa is not implemented.
        markers = {varnas[r].sound for r in affix.members if r in marked}
        # 1.1.5: गित्/कित्/ङित् block this इक् guṇa. णित् does not.
        if markers.intersection({"ग्", "क्", "ङ्"}) or names.intersection(
            {"गित्", "कित्", "ङित्"}
        ):
            continue
        # 1.2.4 makes an अपित् सार्वधातुक affix ङिद्वत्.
        if "सार्वधातुक" in names and "प्" not in markers and "पित्" not in names:
            continue
        visible = state.visible_varnas()
        base_visible, affix_visible = (
            state.visible_varnas(base),
            state.visible_varnas(affix),
        )
        if (
            base_visible
            and visible.index(affix_visible[0]) == visible.index(base_visible[-1]) + 1
        ):
            eligible.append(base)
    return tuple(eligible)


def substitute_vowels(
    state: DerivationState,
    targets: tuple[ElementRef, ...],
    replacements: dict[str, tuple[str, ...]],
) -> DerivationState:
    """Keep the vowel occurrence and extend all containing groups for a second sound."""
    for ref in targets:
        old = next(v for v in state.varnas if v.ref == ref)
        sounds = replacements[old.sound]
        state = replace(
            state,
            varnas=tuple(
                replace(v, sound=sounds[0]) if v.ref == ref else v for v in state.varnas
            ),
        )
        if len(sounds) == 2:
            new_ref = ElementRef(
                1
                + max(
                    [v.ref.id for v in state.varnas] + [g.ref.id for g in state.groups]
                )
            )
            at = next(i for i, v in enumerate(state.varnas) if v.ref == ref) + 1
            groups = []
            for group in state.groups:
                if ref in group.members:
                    pos = group.members.index(ref) + 1
                    group = replace(
                        group,
                        members=(*group.members[:pos], new_ref, *group.members[pos:]),
                    )
                groups.append(group)
            state = replace(
                state,
                varnas=(
                    *state.varnas[:at],
                    Varna(new_ref, sounds[1]),
                    *state.varnas[at:],
                ),
                groups=tuple(groups),
            )
    return state


class Sarvadhatukardhadhatukayoh(Sutra):
    """Apply guṇa to final इक् of the base before an eligible attached affix.

    Affixes must bear सार्वधातुक or आर्धधातुक. The क्ङित् restriction
    (1.1.5), including अपित् सार्वधातुक as ङिद्वत् (1.2.4), is respected.
    This rule does not perform subsequent vowel sandhi or whole-affix
    lopa/pratyaya-lakṣaṇa. Additional root-specific exceptions are separate rules.
    """

    chapter, quarter, number = 7, 3, 84
    text = "सार्वधातुकार्धधातुकयोः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/7/7.3.84.htm"
    )

    def candidates(self, state: DerivationState, base: VarnaGroup) -> tuple[Varna, ...]:
        visible = state.visible_varnas(base)
        return visible[-1:] if visible and visible[-1].sound in GUNA else ()

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        refs = tuple(
            dict.fromkeys(
                v.ref
                for base in eligible_bases(state)
                for v in self.candidates(state, base)
            )
        )
        return (refs,) if refs else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return substitute_vowels(state, targets, GUNA)

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        changes = ", ".join(
            v.sound + " → " + "".join(GUNA[v.sound])
            for v in before.varnas
            if v.ref in targets
        )
        return f"The base ends in इक् before an attached सार्वधातुक/आर्धधातुक affix. Apply गुण: {changes}."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("1.1.2", "1.1.3", "1.1.51"),
            rule_explanations=(
                Adengunah().detail(Adengunah.description),
                IkoGunavriddhi().detail(IkoGunavriddhi.description),
                TaparasTatkalasya().detail(TaparasTatkalasya.description),
            ),
        )
