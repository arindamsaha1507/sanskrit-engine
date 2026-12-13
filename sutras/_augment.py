"""Insertion of an आगम into a derivation state."""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef, Varna


def insert_after(
    state: DerivationState,
    anchor: Varna,
    sound: str,
    designation: str,
    sutra_id: str,
    *,
    before: bool = False,
) -> DerivationState:
    """Insert an आगम after (or before) its anchor, inside all containing groups."""
    new_ref = ElementRef(
        max([g.ref.id for g in state.groups] + [v.ref.id for v in state.varnas]) + 1
    )
    position = next(
        index for index, varna in enumerate(state.varnas) if varna.ref == anchor.ref
    )
    groups = []
    for group in state.groups:
        if anchor.ref in group.members:
            at = group.members.index(anchor.ref) + (0 if before else 1)
            group = replace(
                group, members=(*group.members[:at], new_ref, *group.members[at:])
            )
        groups.append(group)
    at = position + (0 if before else 1)
    return replace(
        state,
        varnas=(
            *state.varnas[:at],
            Varna(new_ref, sound),
            *state.varnas[at:],
        ),
        groups=tuple(groups),
        designations=(*state.designations, Designation(new_ref, designation, sutra_id)),
    )
