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

    def _dependent_reversions(
        self, state: DerivationState, visible: tuple[Varna, ...]
    ) -> tuple[Varna, ...]:
        if len(visible) > 1 and visible[1].sound in self.reverts:
            return (visible[1],)
        return ()

    def _matches(
        self, state: DerivationState
    ) -> dict[ElementRef, tuple[VarnaGroup, Varna, tuple[Varna, ...]]]:
        roots = {fact.bearer for fact in state.designations if fact.name == "धातु"}
        matches: dict[ElementRef, tuple[VarnaGroup, Varna, tuple[Varna, ...]]] = {}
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
            matches[group.ref] = (
                group,
                visible[0],
                self._dependent_reversions(state, visible),
            )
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
        _, initial, followers = match
        sounds = {initial.ref: self.new}
        for follower in followers:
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
        group, initial, followers = self._matches(before)[targets[0]]
        text = f"{group.original_form} begins with {initial.sound}, which becomes {self.new}."
        for follower in followers:
            text += (
                f" A following {follower.sound} was conditioned by it, "
                f"so it becomes {self.reverts[follower.sound]}."
            )
        return text
