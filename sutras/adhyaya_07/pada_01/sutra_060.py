"""7.1.60 मस्जिनशोर्झलि."""

from dataclasses import replace

from step import DerivationState, ElementRef, Step, Varna
from sutra import Sutra
from sutras._augment import insert_after
from sutras.adhyaya_01.pada_01.sutra_047 import MidachoNtyatParah
from sutras.adhyaya_08.pada_02._consonants import JHAL

MASJ = "06.0151"
NASH = "04.0091"


class MasjinashorJhali(Sutra):
    """Insert नुम् in मस्ज् and नश् before a झल्-initial affix."""

    chapter, quarter, number = 7, 1, 60
    text = "मस्जिनशोर्झलि"
    source_url = "https://avg-sanskrit.org/sutras/7-1-60.html"

    def matches(self, state: DerivationState) -> dict[ElementRef, tuple[Varna, bool]]:
        groups = {group.ref: group for group in state.groups}
        visible = {varna.ref: i for i, varna in enumerate(state.visible_varnas())}
        inserted = {fact.bearer for fact in state.designations if fact.name == "नुम्"}
        matches: dict[ElementRef, tuple[Varna, bool]] = {}
        for link in state.attachments:
            base, affix = groups[link.base], groups[link.affix]
            entry = base.dhatu_adesha or base.dhatupatha_entry
            if entry is None or entry.base_index not in {MASJ, NASH}:
                continue
            base_names = {f.name for f in state.designations_for(base.ref)}
            if (
                "धातु" not in base_names
                or "उपदेश" in base_names
                or inserted.intersection(base.members)
            ):
                continue
            names = {f.name for f in state.designations_for(affix.ref)}
            if "प्रत्यय" not in names or "उपदेश" in names:
                continue
            left, right = state.visible_varnas(base), state.visible_varnas(affix)
            if (
                not left
                or not right
                or right[0].sound not in JHAL
                or visible[right[0].ref] != visible[left[-1].ref] + 1
            ):
                continue
            if entry.base_index == MASJ:
                if left[-1].sound == "ज्":
                    matches[base.ref] = (left[-1], True)
            elif (vowel := MidachoNtyatParah.anchor(state, base)) is not None:
                matches[base.ref] = (vowel, False)
        return matches

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        return tuple((ref,) for ref in self.matches(state))

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        match = self.matches(state).get(targets[0]) if len(targets) == 1 else None
        if match is None:
            return None
        anchor, before = match
        return insert_after(state, anchor, "न्", "नुम्", self.sutra_id, before=before)

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        if self.matches(before)[targets[0]][1]:
            return "A झल्-initial प्रत्यय follows मस्ज्. Place the न् of नुम् immediately before final ज्, leaving स् at the start of the cluster for 8.2.29."
        return "A झल्-initial प्रत्यय follows नश्. Place the न् of नुम् after the root’s last vowel under 1.1.47."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        supporting = (
            ("7.1.58", "8.2.29")
            if self.matches(before)[targets[0]][1]
            else (
                "7.1.58",
                "1.1.47",
            )
        )
        return replace(
            super().record(before, after, targets), supporting_sutras=supporting
        )
