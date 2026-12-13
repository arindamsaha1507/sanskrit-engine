"""8.2.34 नहो धः."""

from dataclasses import replace

from step import BlockedApplication, DerivationState, ElementRef, Step
from sutras.adhyaya_08.pada_02._consonants import BeforeJhalOrPadaEnd
from sutras.adhyaya_08.pada_02.sutra_031 import HoDhah


class NahoDhah(BeforeJhalOrPadaEnd):
    """Replace the final ह् of नह् with ध् before झल् or at पदान्त."""

    chapter, quarter, number = 8, 2, 34
    text = "नहो धः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/8/8.2.34.htm"
    )
    replacements = {"ह्": "ध्"}

    def matches(self, state: DerivationState) -> tuple[ElementRef, ...]:
        candidates = super().matches(state)
        if not candidates:
            return ()
        roots = {fact.bearer for fact in state.designations if fact.name == "धातु"}
        endings = set()
        for group in state.groups:
            if group.ref not in roots or group.components:
                continue
            entry = group.dhatu_adesha or group.dhatupatha_entry
            is_nah = (
                entry.base_index == "04.0062"
                if entry is not None
                else group.original_form == "नह्"
            )
            if is_nah and (part := state.visible_varnas(group)):
                endings.add(part[-1].ref)
        return tuple(ref for ref in candidates if ref in endings)

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "Replace final ह् of नह् with ध् before झल् or at पदान्त. This अपवाद takes precedence over 8.2.31 हो ढः."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        step = super().record(before, after, targets)
        return replace(
            step,
            blocked_applications=tuple(
                BlockedApplication("8.2.31", refs, self.detail(step.reason))
                for refs in HoDhah().find_targets(before)
                if set(targets).intersection(refs)
            ),
        )
