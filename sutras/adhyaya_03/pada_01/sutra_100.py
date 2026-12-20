"""3.1.100 गदमदचरयमश्चानुपसर्गे."""

from step import DerivationState, ElementRef, VarnaGroup
from sutras.adhyaya_03.pada_01.sutra_097 import AchoYat

YAM_UPARAME = frozenset({"01.1031", "01.1139"})
ROOTS = frozenset({"01.0054", "01.0927", "04.0105", "01.0640"}) | YAM_UPARAME


def has_upasarga(state: DerivationState, base: VarnaGroup) -> bool:
    """Find a visible prefix in the group sequence leading to this root."""
    for group in reversed(state.groups[: state.groups.index(base)]):
        names = {fact.name for fact in state.designations_for(group.ref)}
        if "धातु" in names:
            break
        if "उपसर्ग" in names and state.visible_varnas(group):
            return True
    return False


class GadamadacharayamashChanupasarge(AchoYat):
    chapter, quarter, number = 3, 1, 100
    text = "गदमदचरयमश्चानुपसर्गे"
    source_url = "https://avg-sanskrit.org/sutras/3-1-100.html"

    def eligible(self, state: DerivationState, group: VarnaGroup) -> bool:
        entry = group.dhatu_adesha or group.dhatupatha_entry
        return (
            entry is not None
            and entry.base_index in ROOTS
            and not has_upasarga(state, group)
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "Attach यत् after the listed गद्, मद्, चर् or यम् when used without an उपसर्ग. For यम् this condition also restricts 3.1.98."
