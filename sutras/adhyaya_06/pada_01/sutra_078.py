"""6.1.78 एचोऽयवायावः."""

from dataclasses import replace

from pratyahara import adir_antyena_sah_eta
from step import DerivationState, ElementRef, Step
from sutra import Sutra
from sutras.adhyaya_07.pada_03.sutra_084 import substitute_vowels

ECH_SUBSTITUTES: dict[str, tuple[str, ...]] = {
    "ए": ("अ", "य्"),
    "ओ": ("अ", "व्"),
    "ऐ": ("आ", "य्"),
    "औ": ("आ", "व्"),
}
AC = frozenset((*adir_antyena_sah_eta("अ", "च्")[0].sounds, "आ", "ई", "ऊ", "ॠ", "ॡ"))


class EchoYavayavah(Sutra):
    """Replace एच् before a vowel in the state's continuous visible sequence.

    The following vowel is preserved. Both replacement sounds belong to every
    group that contained the original एच्. Separate पदान्त/प्रगृह्य exceptions
    are not implemented by this rule.
    """

    chapter, quarter, number = 6, 1, 78
    text = "एचोऽयवायावः"
    source_url = "https://ashtadhyayi-lite.github.io/sutra/6.1.78.html"

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        visible = state.visible_varnas()
        refs = tuple(
            left.ref
            for left, right in zip(visible, visible[1:])
            if left.sound in ECH_SUBSTITUTES and right.sound in AC
        )
        return (refs,) if refs else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return substitute_vowels(state, targets, ECH_SUBSTITUTES)

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        changes = ", ".join(
            v.sound + " → " + "".join(ECH_SUBSTITUTES[v.sound])
            for v in before.varnas
            if v.ref in targets
        )
        return f"In संहिता, एच् is followed by अच्. Apply the corresponding substitution: {changes}. The following vowel remains unchanged."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("1.3.10",),
            rule_explanations=(
                self.detail(
                    "The substitutions correspond in order: ए → अय्, ओ → अव्, ऐ → आय्, औ → आव्. The retained य्/व् is part of the substitute, not an इत् marker."
                ),
            ),
        )
