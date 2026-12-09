"""Insertion of an आगम into a derivation state."""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef, Varna


def insert_after(
    state: DerivationState,
    anchor: Varna,
    sound: str,
    designation: str,
    sutra_id: str,
) -> DerivationState:
    """Insert an आगम varṇa after `anchor`, within the anchor's group if it has one."""
    new_ref = ElementRef(
        max([g.ref.id for g in state.groups] + [v.ref.id for v in state.varnas]) + 1
    )
    position = next(
        index for index, varna in enumerate(state.varnas) if varna.ref == anchor.ref
    )
    groups = []
    for group in state.groups:
        if anchor.ref in group.members:
            at = group.members.index(anchor.ref) + 1
            group = replace(
                group, members=(*group.members[:at], new_ref, *group.members[at:])
            )
        groups.append(group)
    return replace(
        state,
        varnas=(
            *state.varnas[: position + 1],
            Varna(new_ref, sound),
            *state.varnas[position + 1 :],
        ),
        groups=tuple(groups),
        designations=(*state.designations, Designation(new_ref, designation, sutra_id)),
    )
