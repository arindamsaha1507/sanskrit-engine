"""2.4.56 अजेर्व्यघञपोः."""

from dataclasses import replace

from step import DerivationState, ElementRef, Step
from sutras.adhyaya_02.pada_04._dhatu_adesha import DhatuAdesha


class AjerVyaghanApoh(DhatuAdesha):
    """Substitute वी for अज् in an eligible आर्धधातुक context."""

    chapter, quarter, number = 2, 4, 56
    text = "अजेर्व्यघञपोः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/2/2.4.56.htm"
    )
    source_index = "01.0262"
    substitute_index = "02.0043"
    exceptions = frozenset({"घञ्", "अप्", "क्यप्"})

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        eligible = super().find_targets(state)
        if not eligible:
            return ()
        groups = {group.ref: group for group in state.groups}
        affixes = {link.base: groups[link.affix].pratyaya for link in state.attachments}
        refs = tuple(
            ref
            for ref in eligible[0]
            if (
                affix.aupadeshika
                if (affix := affixes.get(ref))
                else self.intended_affix
            )
            not in self.exceptions
        )
        return (refs,) if refs else ()

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        step = super().record(before, after, targets)
        return replace(
            step,
            rule_explanations=(
                *step.rule_explanations,
                self.detail(
                    "The sūtra excludes घञ् and अप्. The Kāśikā also excludes क्यप् "
                    "and permits either अज् or वी before a वलादि आर्धधातुक affix. "
                    "This derivation uses the वी branch."
                ),
            ),
        )
