"""8.2.78 उपधायां च.

See https://ashtadhyayi.com/sutraani/8/2/78.
"""

from dataclasses import replace

from step import DerivationState, ElementRef, Step, Varna
from sutra import Sutra
from sutras.adhyaya_01.pada_01.sutra_065 import AloNtyatPurvaUpadha
from sutras.adhyaya_01.pada_02.sutra_027 import UkaloJjhrasvaDirghaplutah

_IK = frozenset(("इ", "उ", "ऋ", "ऌ"))


class UpadhayamCha(Sutra):
    """A short इक् before र् or व् in the उपधा of a धातु lengthens before a हल्.

    As in उर्द् → ऊर्द्, कुर्द् → कूर्द् and पुर्व् → पूर्व्. The exception of
    8.2.79 न भकुर्छुराम् is not modelled.
    """

    chapter, quarter, number = 8, 2, 78
    text = "उपधायां च"

    def _matches(self, state: DerivationState) -> dict[ElementRef, tuple[Varna, Varna]]:
        roots = {fact.bearer for fact in state.designations if fact.name == "धातु"}
        matches: dict[ElementRef, tuple[Varna, Varna]] = {}
        seen_vowels: set[ElementRef] = set()
        for group in state.groups:
            if group.ref not in roots or group.elision is not None:
                continue
            visible = state.visible_varnas(group)
            upadha = AloNtyatPurvaUpadha.of(state, group)
            if upadha is None or len(visible) < 3:
                continue
            ik, last = visible[-3], visible[-1]
            if (
                ik.sound in _IK
                and ik.ref not in seen_vowels
                and upadha.sound in {"र्", "व्"}
                and last.sound.endswith("्")
            ):
                # After lopa, the root and its सनाद्यन्त group may expose the
                # same occurrence. Lengthen it through a single application.
                matches[group.ref] = (ik, upadha)
                seen_vowels.add(ik.ref)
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
        ik, _ = match
        return replace(
            state,
            varnas=tuple(
                replace(
                    varna,
                    sound=UkaloJjhrasvaDirghaplutah.dirgha_of(varna.sound)
                    or varna.sound,
                )
                if varna.ref == ik.ref
                else varna
                for varna in state.varnas
            ),
        )

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("1.1.65", "1.2.27"),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        ik, upadha = self._matches(before)[targets[0]]
        return (
            f"{upadha.sound} is the उपधा and a हल् follows, so the preceding "
            f"{ik.sound} becomes its दीर्घ "
            f"{UkaloJjhrasvaDirghaplutah.dirgha_of(ik.sound)}."
        )
