"""8.2.36 व्रश्चभ्रस्जसृजमृजयजराजभ्राजच्छशां षः."""

from dataclasses import replace

from step import BlockedApplication, DerivationState, ElementRef, Step
from sutras.adhyaya_08.pada_02._consonants import BeforeJhalOrPadaEnd, visible_for
from sutras.adhyaya_08.pada_02.sutra_030 import ChohKuh

# Identify the named roots by Dhātupāṭha entry so forms like त्यज् do not
# qualify through a spelling suffix. For भ्राज् use the टुभ्राजृँ reading.
VRASHCHADI = frozenset(
    (
        "06.0012",
        "06.0004",
        "04.0075",
        "06.0150",
        "02.0061",
        "10.0386",
        "01.1157",
        "01.0956",
        "01.0957",
    )
)


class VrashchadibhyahShah(BeforeJhalOrPadaEnd):
    """Replace the final sound of a named root or a छ्/श् ending with ष्."""

    chapter, quarter, number = 8, 2, 36
    text = "व्रश्चभ्रस्जसृजमृजयजराजभ्राजच्छशां षः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/8/8.2.36.htm"
    )
    replacements = dict.fromkeys(("च्", "ज्", "छ्", "श्"), "ष्")

    def matches(self, state: DerivationState) -> tuple[ElementRef, ...]:
        named_ends = {
            visible[-1].ref
            for group in state.groups
            if group.dhatupatha_entry is not None
            and group.dhatupatha_entry.base_index in VRASHCHADI
            and (visible := state.visible_varnas(group))
        }
        general = {
            v.ref for v in visible_for(state, self.sutra_id) if v.sound in {"छ्", "श्"}
        }
        return tuple(
            ref for ref in super().matches(state) if ref in named_ends or ref in general
        )

    def chcha_prefixes(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> frozenset[ElementRef]:
        """The छ् substitution covers the whole च्छ्, including its तुक्."""
        visible = visible_for(state, self.sutra_id)
        tuk = {f.bearer for f in state.designations if f.name == "तुक्"}
        return frozenset(
            left.ref
            for left, right in zip(visible, visible[1:])
            if right.ref in targets
            and right.sound == "छ्"
            and (left.sound == "च्" or left.ref in tuk)
            and any(
                left.ref in g.members and right.ref in g.members for g in state.groups
            )
        )

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        after = super().transform(state, targets)
        if after is None:
            return None
        prefixes = self.chcha_prefixes(state, targets)
        return replace(
            after,
            varnas=tuple(
                replace(v, lupta=True) if v.ref in prefixes else v for v in after.varnas
            ),
        )

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        step = super().record(before, after, targets)
        competing = ChohKuh().matches(before)
        prefixes = self.chcha_prefixes(before, targets)
        return replace(
            step,
            supporting_sutras=("8.2.1",),
            rule_explanations=(
                self.detail(
                    "The whole च्छ् cluster, including its recorded तुक् when present, is replaced by a single ष्."
                ),
            )
            if prefixes
            else (),
            blocked_applications=tuple(
                BlockedApplication(
                    "8.2.30",
                    (ref,),
                    self.detail(
                        "The more specific 8.2.36 prescribes ष् in place of the क-वर्ग substitute."
                    ),
                )
                for ref in targets
                if ref in competing
            ),
        )
