"""Target grouping for the scope of 1.1.6 दीधीवेवीटाम्."""

from step import DerivationState, ElementRef
from sutras.adhyaya_01.pada_01.sutra_003 import IK_GUNA

DIDHI_VEVI = frozenset({"02.0071", "02.0072"})


def didhi_vevi_it_refs(state: DerivationState) -> frozenset[ElementRef]:
    members = {f.bearer for f in state.designations if f.name == "इट्"}
    for group in state.groups:
        entry = group.dhatu_adesha or group.dhatupatha_entry
        if entry is not None and entry.base_index in DIDHI_VEVI:
            members.update(group.members)
    return frozenset(
        v.ref for v in state.varnas if v.ref in members and v.sound in IK_GUNA
    )


def grade_target_groups(
    state: DerivationState, refs: tuple[ElementRef, ...]
) -> tuple[tuple[ElementRef, ...], ...]:
    """Give the prohibition a separate proposal from unrelated grade changes."""
    if not refs:
        return ()
    protected = didhi_vevi_it_refs(state)
    return tuple(
        part
        for blocked in (False, True)
        if (part := tuple(ref for ref in refs if (ref in protected) == blocked))
    )
