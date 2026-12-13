"""1.2.2 विज इट्."""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef
from sutra import Sutra


# The two भयचलनयोः entries for ओँविजीँ in the Dhātupāṭha.
VIJ_ROOTS = frozenset({"06.0009", "07.0023"})


class VijaIt(Sutra):
    """Treat an इट्-initial affix after ओँविजीँ as ङित्."""

    chapter, quarter, number = 1, 2, 2
    text = "विज इट्"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/1/1.2.2.htm"
    )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        groups = {group.ref: group for group in state.groups}
        augments = {fact.bearer for fact in state.designations if fact.name == "इट्"}
        if not augments:
            return ()

        targets = []
        for link in state.attachments:
            entry = groups[link.base].dhatupatha_entry
            if entry is None or entry.base_index not in VIJ_ROOTS:
                continue
            names = {fact.name for fact in state.designations_for(link.affix)}
            if "प्रत्यय" not in names or names & {"उपदेश", "ङित्", "ङिद्वत्"}:
                continue
            visible = state.visible_varnas(groups[link.affix])
            if visible and visible[0].ref in augments:
                targets.append(link.affix)
        return (tuple(dict.fromkeys(targets)),) if targets else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return replace(
            state,
            designations=state.designations
            + tuple(Designation(ref, "ङिद्वत्", self.sutra_id) for ref in targets),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return (
            "The affix after ओँविजीँ begins with the इट् augment. Treat it as ङित् "
            "(ङिद्वत्), so 1.1.5 blocks इक्-based गुण and वृद्धि."
        )
