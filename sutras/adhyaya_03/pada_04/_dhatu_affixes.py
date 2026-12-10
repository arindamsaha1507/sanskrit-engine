"""Shared scope for the धातोः affix designations, not mere adjacency."""

from pratyaya import Pratyaya
from step import DerivationState, VarnaGroup

TING = frozenset(
    {
        "तिप्",
        "तस्",
        "झि",
        "सिप्",
        "थस्",
        "थ",
        "मिप्",
        "वस्",
        "मस्",
        "त",
        "आताम्",
        "झ",
        "थास्",
        "आथाम्",
        "ध्वम्",
        "इट्",
        "वहि",
        "महिङ्",
    }
)


def prescribed_from_dhatu(affix: Pratyaya) -> bool:
    if affix.dhatoh is not None:
        return affix.dhatoh
    # The explicit धातोः heading at 3.1.91. Earlier rules must supply
    # their own context; e.g. 3.1.5 सन् is not covered merely by following a root.
    try:
        chapter, pada, number = map(int, affix.introduced_by.split("."))
    except ValueError:
        return False
    return (3, 1, 91) <= (chapter, pada, number) <= (3, 4, 117)


def sarvadhatuka_kind(state: DerivationState, group: VarnaGroup) -> bool | None:
    """True for तिङ्/शित्, False for the remainder, None pending श् marking."""
    affix = group.pratyaya
    if affix is None or not prescribed_from_dhatu(affix):
        return None
    if affix.introduced_by == "3.4.78" and affix.aupadeshika in TING:
        return True
    varnas = {v.ref: v for v in state.varnas}
    marked = {f.bearer for f in state.designations if f.name == "इत्"}
    if any(varnas[r].sound == "श्" and r in marked for r in group.members):
        return True
    if group.members and varnas[group.members[0]].sound == "श्":
        return None  # Do not misclassify before 1.3.8 has established शित्.
    return False
