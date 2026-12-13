"""6.1.58 सृजिदृशोर्झल्यमकिति."""

from dataclasses import replace

from step import BlockedApplication, DerivationState, ElementRef, Step
from sutra import Sutra
from sutras._augment import insert_after
from sutras.adhyaya_01.pada_01.sutra_047 import MidachoNtyatParah
from sutras.adhyaya_01.pada_02.sutra_001 import affix_it_sounds
from sutras.adhyaya_03.pada_04._dhatu_affixes import prescribed_from_dhatu
from sutras.adhyaya_07.pada_03.sutra_086 import PugantalaghupadhasyaCha
from sutras.adhyaya_08.pada_02._consonants import JHAL

ROOTS = frozenset({"04.0075", "06.0150", "01.1143"})


class SrijidrishorJhalyamAkiti(Sutra):
    """Add अम् to सृज् or दृश् before a झल्-initial, non-कित् verbal affix."""

    chapter, quarter, number = 6, 1, 58
    text = "सृजिदृशोर्झल्यमकिति"
    source_url = "https://avg-sanskrit.org/sutras/6-1-58.html"

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        groups = {group.ref: group for group in state.groups}
        visible = state.visible_varnas()
        positions = {v.ref: i for i, v in enumerate(visible)}
        augmented = {fact.bearer for fact in state.designations if fact.name == "अम्"}
        refs = []
        for link in state.attachments:
            base, affix = groups[link.base], groups[link.affix]
            if (
                base.dhatupatha_entry is None
                or base.dhatupatha_entry.base_index not in ROOTS
                or augmented.intersection(base.members)
                or affix.pratyaya is None
                or not prescribed_from_dhatu(affix.pratyaya)
            ):
                continue
            names = {fact.name for fact in state.designations_for(affix.ref)}
            left, right = state.visible_varnas(base), state.visible_varnas(affix)
            if (
                "प्रत्यय" not in names
                or names.intersection({"उपदेश", "कित्"})
                or "क्" in affix_it_sounds(state, affix)
                or not left
                or not right
                or right[0].sound not in JHAL
                or positions[right[0].ref] != positions[left[-1].ref] + 1
            ):
                continue
            if (anchor := MidachoNtyatParah.anchor(state, base)) is not None:
                refs.append(anchor.ref)
        return (tuple(dict.fromkeys(refs)),) if refs else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        varnas = {v.ref: v for v in state.varnas}
        for ref in targets:
            state = insert_after(state, varnas[ref], "अ", "अम्", self.sutra_id)
        return state

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "A झल्-initial verbal affix without कित् follows सृज् or दृश्. Insert the अ of मित् अम् after the base's last vowel."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("1.1.47", "1.3.3", "1.3.9"),
            blocked_applications=tuple(
                BlockedApplication(
                    "7.3.86",
                    refs,
                    self.detail(
                        "The specific अम् rule takes precedence over उपधा-guṇa."
                    ),
                )
                for refs in PugantalaghupadhasyaCha().find_targets(before)
                if set(targets).intersection(refs)
            ),
        )
