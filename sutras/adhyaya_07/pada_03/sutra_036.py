"""7.3.36 अर्तिह्रीव्लीरीक्नूयीक्ष्माय्यातां पुङ्णौ."""

from dataclasses import replace

from step import DerivationState, ElementRef, Step
from sutra import Sutra
from sutras.adhyaya_01.pada_01.sutra_046 import AdyantauTakitau

NAMED_ROOTS = frozenset(
    {
        "01.1086",  # ऋ गतिप्रापणयोः
        "03.0017",  # ऋ गतौ
        "03.0003",  # ह्री
        "09.0037",  # व्ली
        "09.0038",  # ब्ली, the alternate reading of व्ली
        "04.0033",  # रीङ्
        "09.0035",  # री
        "01.0558",  # क्नूयीँ
        "01.0559",  # क्ष्मायीँ
    }
)


class PungNau(Sutra):
    """Add final पुक् to the named or आ-final dhātu before णिच्."""

    chapter, quarter, number = 7, 3, 36
    text = "अर्तिह्रीव्लीरीक्नूयीक्ष्माय्यातां पुङ्णौ"
    source_url = "https://ashtadhyayi-lite.github.io/sutra/7.3.36.html"

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        groups = {group.ref: group for group in state.groups}
        visible = state.visible_varnas()
        positions = {varna.ref: i for i, varna in enumerate(visible)}
        inserted = {fact.bearer for fact in state.designations if fact.name == "पुक्"}
        roots = {fact.bearer for fact in state.designations if fact.name == "धातु"}
        refs = []
        for link in state.attachments:
            if link.base not in roots:
                continue
            base, affix = groups[link.base], groups[link.affix]
            if (
                affix.pratyaya is None
                or affix.pratyaya.aupadeshika != "णिच्"
                or inserted.intersection(base.members)
            ):
                continue
            names = {fact.name for fact in state.designations_for(affix.ref)}
            if "प्रत्यय" not in names or "उपदेश" in names:
                continue
            left, right = state.visible_varnas(base), state.visible_varnas(affix)
            if (
                not left
                or not right
                or positions[right[0].ref] != positions[left[-1].ref] + 1
            ):
                continue
            entry = base.dhatupatha_entry
            if left[-1].sound == "आ" or (
                entry is not None and entry.base_index in NAMED_ROOTS
            ):
                refs.append(left[-1].ref)
        return (tuple(dict.fromkeys(refs)),) if refs else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        varnas = {varna.ref: varna for varna in state.varnas}
        for ref in targets:
            state = AdyantauTakitau.place_kit(
                state, varnas[ref], "प्", "पुक्", self.sutra_id
            )
        return state

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "णिच् follows a named or आ-final धातु. Add पुक् to the end of the धातु. Its visible प् belongs to the base by 1.1.46."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("1.1.46", "1.3.3", "1.3.9"),
        )
