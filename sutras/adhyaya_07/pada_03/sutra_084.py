"""7.3.84 सार्वधातुकार्धधातुकयोः."""

from dataclasses import replace

from step import DerivationState, ElementRef, Step, Varna, VarnaGroup
from sutra import Sutra
from sutras.adhyaya_01.pada_01._grade import grade_target_groups
from sutras.adhyaya_01.pada_02.sutra_001 import affix_it_sounds
from sutras.adhyaya_06.pada_04.sutra_048 import has_final_vowel_lopa
from sutras.adhyaya_01.pada_01.sutra_070 import TaparasTatkalasya

from sutras.adhyaya_01.pada_01.sutra_002 import Adengunah
from sutras.adhyaya_01.pada_01.sutra_003 import IK_GUNA as GUNA, IkoGunavriddhi
from sutras.adhyaya_01.pada_03.sutra_002 import VOWELS


def guna_contexts(
    state: DerivationState, *, vowel_initial: bool = False
) -> tuple[tuple[VarnaGroup, bool], ...]:
    """Pair each eligible base with whether its affix triggers 1.1.5."""
    groups = {g.ref: g for g in state.groups}
    visible = state.visible_varnas()
    contexts = []
    for link in state.attachments:
        base, affix = groups[link.base], groups[link.affix]
        if has_final_vowel_lopa(state, base):
            continue
        names = {f.name for f in state.designations_for(affix.ref)}
        if not names.intersection({"सार्वधातुक", "आर्धधातुक"}):
            continue
        left, right = state.visible_varnas(base), state.visible_varnas(affix)
        if (
            not left
            or not right
            or (vowel_initial and right[0].sound.removesuffix("३") not in VOWELS)
            or visible.index(right[0]) != visible.index(left[-1]) + 1
        ):
            continue
        markers = affix_it_sounds(state, affix)
        prohibited = bool(
            markers & {"ग्", "क्", "ङ्"} or names & {"गित्", "कित्", "ङित्", "ङिद्वत्"}
        )
        # Preserve the existing 1.2.4 treatment of अपित् सार्वधातुक affixes.
        if "सार्वधातुक" in names and "प्" not in markers and "पित्" not in names:
            prohibited = True
        contexts.append((base, prohibited))
    return tuple(contexts)


def grade_affix_causes(
    state: DerivationState, bases: tuple[VarnaGroup, ...]
) -> dict[ElementRef, ElementRef]:
    """Associate grade targets with the adjacent affix that licenses the grade."""
    groups = {group.ref: group for group in state.groups}
    positions = {v.ref: i for i, v in enumerate(state.visible_varnas())}
    return {
        member: link.affix
        for base in bases
        for link in state.attachments
        if link.base == base.ref
        and (left := state.visible_varnas(base))
        and (right := state.visible_varnas(groups[link.affix]))
        and positions[right[0].ref] == positions[left[-1].ref] + 1
        for member in base.members
    }


def substitute_vowels(
    state: DerivationState,
    targets: tuple[ElementRef, ...],
    replacements: dict[str, tuple[str, ...]],
    *,
    grade_affixes: dict[ElementRef, ElementRef] | None = None,
) -> DerivationState:
    """Keep the vowel occurrence and extend all containing groups for a second sound."""
    for ref in targets:
        old = next(v for v in state.varnas if v.ref == ref)
        sounds = replacements[old.sound]
        state = replace(
            state,
            varnas=tuple(
                replace(
                    v,
                    sound=sounds[0],
                    grade_affix=(grade_affixes or {}).get(ref),
                )
                if v.ref == ref
                else v
                for v in state.varnas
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

    def targets_by_prohibition(
        self, state: DerivationState, *, prohibited: bool
    ) -> tuple[ElementRef, ...]:
        return tuple(
            dict.fromkeys(
                v.ref
                for base, blocked in guna_contexts(state)
                if blocked == prohibited
                for v in self.candidates(state, base)
            )
        )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        # Separate blocked targets so 1.1.5 cannot suppress an unrelated base.
        return tuple(
            targets
            for blocked in (False, True)
            for targets in grade_target_groups(
                state, self.targets_by_prohibition(state, prohibited=blocked)
            )
        )

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return substitute_vowels(
            state,
            targets,
            GUNA,
            grade_affixes=grade_affix_causes(
                state, tuple(base for base, _ in guna_contexts(state))
            ),
        )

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
