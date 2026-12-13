"""6.1.16 ग्रहिज्यावयिव्यधिवष्टिविचतिवृश्चतिपृच्छतिभृज्जतीनां ङिति च."""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef, Step, Varna
from sutra import Sutra
from sutras.adhyaya_01.pada_02.sutra_001 import affix_it_sounds
from sutras.adhyaya_01.pada_02.varttika_vyaceh_kutaditvam import VYACH
from sutras.adhyaya_01.pada_03.sutra_002 import VOWELS

VE = "01.1161"
GRAHI_ROOTS = frozenset(
    {
        "09.0071",
        "09.0034",
        VE,
        "04.0078",
        "02.0075",
        VYACH,
        "06.0012",
        "06.0149",
        "06.0004",
    }
)
SAMPRASARANA = {"य्": "इ", "व्": "उ", "र्": "ऋ", "ल्": "ऌ"}
SAMPRASARANA_NAME = "सम्प्रसारण"


class Grahijyadi(Sutra):
    """Apply सम्प्रसारण to the listed roots before a कित् or ङित् affix."""

    chapter, quarter, number = 6, 1, 16
    text = "ग्रहिज्यावयिव्यधिवष्टिविचतिवृश्चतिपृच्छतिभृज्जतीनां ङिति च"
    source_url = "https://ashtadhyayi-lite.github.io/sutra/6.1.16.html"

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        groups = {group.ref: group for group in state.groups}
        vocalized = {
            fact.bearer for fact in state.designations if fact.name == SAMPRASARANA_NAME
        }
        targets = []
        for link in state.attachments:
            base, affix = groups[link.base], groups[link.affix]
            entry = base.dhatupatha_entry
            if entry is not None and entry.base_index != VE:
                entry = base.dhatu_adesha or entry
            if entry is None or entry.base_index not in GRAHI_ROOTS:
                continue
            names = {fact.name for fact in state.designations_for(affix.ref)}
            if (
                "प्रत्यय" not in names
                or "उपदेश" in names
                or not state.visible_varnas(affix)
            ):
                continue
            if entry.base_index == "06.0149" and affix.original_form == "नङ्":
                continue  # प्रश्न is taught as a nipātana under 3.2.117.
            markers = affix_it_sounds(state, affix)
            apit_sarvadhatuka = "सार्वधातुक" in names and not (
                "पित्" in names or "प्" in markers
            )
            if not (
                names & {"कित्", "ङित्", "ङिद्वत्"}
                or markers & {"क्", "ङ्"}
                or apit_sarvadhatuka
            ):
                continue
            visible = state.visible_varnas(base)
            # वयि denotes the लिट् substitute of वेञ् (2.4.41).
            if entry.base_index == VE and tuple(v.sound for v in visible) != (
                "व्",
                "अ",
                "य्",
            ):
                continue
            for left, right in reversed(tuple(zip(visible, visible[1:]))):
                # 6.1.37 prohibits a second vocalization before सम्प्रसारण.
                if (
                    left.sound in SAMPRASARANA
                    and right.sound in VOWELS
                    and right.ref not in vocalized
                ):
                    targets.append((left.ref, right.ref))
                    break
        return tuple(dict.fromkeys(targets))

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        semivowel, following = targets

        def change(varna: Varna) -> Varna:
            if varna.ref == semivowel:
                return replace(varna, sound=SAMPRASARANA[varna.sound])
            if varna.ref == following:
                return replace(varna, lupta=True)
            return varna

        return replace(
            state,
            varnas=tuple(change(varna) for varna in state.varnas),
            designations=state.designations
            + (Designation(semivowel, SAMPRASARANA_NAME, self.sutra_id),),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        semivowel = next(
            varna.sound for varna in before.varnas if varna.ref == targets[0]
        )
        return (
            f"Before the कित् or ङित् affix, replace {semivowel} with {SAMPRASARANA[semivowel]}. "
            "By 6.1.108 the new vowel also replaces the following vowel (पूर्वरूप)."
        )

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("1.1.45", "6.1.37", "6.1.108"),
        )
