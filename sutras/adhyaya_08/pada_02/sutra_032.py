"""8.2.32 दादेर्धातोर्घः."""

from dataclasses import replace

from step import BlockedApplication, DerivationState, ElementRef, Step
from sutras.adhyaya_08.pada_02._consonants import BeforeJhalOrPadaEnd
from sutras.adhyaya_08.pada_02.sutra_031 import HoDhah


class DaderDhatorGhah(BeforeJhalOrPadaEnd):
    """Replace root-final ह् with घ् before झल् or at पदान्त for a taught द्-initial root."""

    chapter, quarter, number = 8, 2, 32
    text = "दादेर्धातोर्घः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/8/8.2.32.htm"
    )
    replacements = {"ह्": "घ्"}

    def matches(self, state: DerivationState) -> tuple[ElementRef, ...]:
        candidates = super().matches(state)
        if not candidates:
            return ()
        roots = {fact.bearer for fact in state.designations if fact.name == "धातु"}
        root_ends = set()
        for group in state.groups:
            if group.ref not in roots or group.components:
                continue
            entry = group.dhatu_adesha or group.dhatupatha_entry
            taught_root = entry.dhatu if entry is not None else group.original_form
            if taught_root.startswith("द") and (part := state.visible_varnas(group)):
                root_ends.add(part[-1].ref)
        return tuple(ref for ref in candidates if ref in root_ends)

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return (
            "The root begins with द् in its उपदेश. Its final ह् becomes घ् "
            "before झल् or at पदान्त under the अपवाद to 8.2.31."
        )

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
