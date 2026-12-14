"""1.1.39 कृन्मेजन्तः."""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef, VarnaGroup
from sutra import Sutra


MECH = frozenset({"म्", "ए", "ओ", "ऐ", "औ"})


class Krinmejantah(Sutra):
    """Assign अव्यय to a form ending in a taught म्- or एच्-final कृत् affix.

    Read the affix ending after इत्-lopa and pronunciation-only omissions.
    Use the resulting कृदन्त group that already represents the base and suffix.
    """

    chapter, quarter, number = 1, 1, 39
    text = "कृन्मेजन्तः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/1/1.1.39.htm"
    )

    @staticmethod
    def _ending(state: DerivationState, affix: VarnaGroup) -> str:
        visible = state.visible_varnas(affix)
        if not visible:
            return ""
        return (affix.upadesha_final or visible[-1].sound).removesuffix("३")

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        krt = {fact.bearer for fact in state.designations if fact.name == "कृत्"}
        if not (krt and state.attachments):
            return ()
        krt.difference_update(
            fact.bearer for fact in state.designations if fact.name == "उपदेश"
        )
        avyaya = {fact.bearer for fact in state.designations if fact.name == "अव्यय"}
        groups = {group.ref: group for group in state.groups}
        qualifying = {
            (link.base, link.affix)
            for link in state.attachments
            if link.affix in krt and self._ending(state, groups[link.affix]) in MECH
        }
        return tuple(
            (group.ref,)
            for group in state.groups
            if group.components in qualifying and group.ref not in avyaya
        )

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return replace(
            state,
            designations=(
                *state.designations,
                Designation(targets[0], "अव्यय", self.sutra_id),
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        groups = {group.ref: group for group in before.groups}
        affix = groups[groups[targets[0]].components[-1]]
        ending = self._ending(before, affix)
        return (
            f"The taught कृत् affix has a म् or एच् ending after marker removal ({ending} in {affix.original_form}). "
            "The whole कृदन्त receives अव्यय-संज्ञा."
        )
