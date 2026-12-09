"""Shared logic for the root-initial substitutions of 6.1.64 and 6.1.65."""

from dataclasses import replace
from typing import ClassVar

from step import DerivationState, ElementRef, Varna, VarnaGroup
from sutra import Sutra


class RootInitialSutra(Sutra):
    """Replace a particular initial sound of a धातु."""

    old: ClassVar[str]
    new: ClassVar[str]
    # Roots whose initial is taught as a retained exception.
    exceptions: ClassVar[frozenset[str]] = frozenset()
    # Sounds that depended on the replaced initial and revert with it.
    reverts: ClassVar[dict[str, str]] = {}

    def _matches(
        self, state: DerivationState
    ) -> dict[ElementRef, tuple[VarnaGroup, Varna, Varna | None]]:
        roots = {fact.bearer for fact in state.designations if fact.name == "धातु"}
        matches: dict[ElementRef, tuple[VarnaGroup, Varna, Varna | None]] = {}
        for group in state.groups:
            if (
                group.ref not in roots
                or group.elision is not None
                or group.original_form in self.exceptions
            ):
                continue
            visible = state.visible_varnas(group)
            if not visible or visible[0].sound != self.old:
                continue
            follower = visible[1] if len(visible) > 1 else None
            if follower is not None and follower.sound not in self.reverts:
                follower = None
            matches[group.ref] = (group, visible[0], follower)
        return matches

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        return tuple((ref,) for ref in self._matches(state))

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        match = self._matches(state).get(targets[0]) if len(targets) == 1 else None
        if match is None:
            return None
        _, initial, follower = match
        sounds = {initial.ref: self.new}
        if follower is not None:
            sounds[follower.ref] = self.reverts[follower.sound]
        return replace(
            state,
            varnas=tuple(
                replace(varna, sound=sounds[varna.ref])
                if varna.ref in sounds
                else varna
                for varna in state.varnas
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        group, initial, follower = self._matches(before)[targets[0]]
        text = f"{group.original_form} begins with {initial.sound}, which becomes {self.new}."
        if follower is not None:
            text += (
                f" The following {follower.sound} was conditioned by it, "
                f"so it becomes {self.reverts[follower.sound]}."
            )
        return text
