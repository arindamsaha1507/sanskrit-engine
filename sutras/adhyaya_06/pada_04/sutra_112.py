"""6.4.112 श्नाऽभ्यस्तयोरातः and the related दरिद्रा vārttika."""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef, Step
from sutra import Sutra
from sutras.adhyaya_01.pada_02.sutra_001 import affix_it_sounds


class FinalAaLopa(Sutra):
    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return replace(
            state,
            varnas=tuple(
                replace(v, lupta=True) if v.ref in targets else v for v in state.varnas
            ),
            designations=state.designations
            + tuple(Designation(ref, "लोप", self.sutra_id) for ref in targets),
        )

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets), supporting_sutras=("1.1.60",)
        )


class ShnabhyastayorAtah(FinalAaLopa):
    """Elide final आ of a श्ना-ending or अभ्यस्त base before कित्/ङित् सार्वधातुक."""

    chapter, quarter, number = 6, 4, 112
    text = "श्नाऽभ्यस्तयोरातः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/6/6.4.112.htm"
    )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        abhyastas = {f.bearer for f in state.designations if f.name == "अभ्यस्त"}
        shna_ends = {
            group.ref: part[-1].ref
            for group in state.groups
            if group.pratyaya is not None
            and group.pratyaya.aupadeshika == "श्ना"
            and (part := state.visible_varnas(group))
        }
        if not (abhyastas or shna_ends):
            return ()

        shna_junctions = {
            (link.base, shna_ends[link.affix])
            for link in state.attachments
            if link.affix in shna_ends
        }
        shna_final_refs = set(shna_ends.values())
        groups = {group.ref: group for group in state.groups}
        visible = state.visible_varnas()
        positions = {v.ref: i for i, v in enumerate(visible)}
        refs = []
        for link in state.attachments:
            base, affix = groups[link.base], groups[link.affix]
            left, right = state.visible_varnas(base), state.visible_varnas(affix)
            if not left or not right or not (position := positions[right[0].ref]):
                continue
            final = visible[position - 1]
            if final.sound != "आ" or not (
                (link.base, final.ref) in shna_junctions
                or (
                    final.ref == left[-1].ref
                    and (base.ref in abhyastas or final.ref in shna_final_refs)
                )
            ):
                continue
            names = {f.name for f in state.designations_for(affix.ref)}
            if "सार्वधातुक" not in names or "उपदेश" in names:
                continue
            markers = affix_it_sounds(state, affix)
            if (
                names.intersection({"कित्", "ङित्", "ङिद्वत्"})
                or markers.intersection({"क्", "ङ्"})
                or ("प्" not in markers and "पित्" not in names)
            ):
                refs.append(final.ref)
        return tuple((ref,) for ref in dict.fromkeys(refs))

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "Elide the final आ of a श्ना-ending or अभ्यस्त base before a कित् or ङित् सार्वधातुक affix. An अपित् सार्वधातुक affix counts as ङित् under 1.2.4."


class DaridraArdhadhatukaLopa(FinalAaLopa):
    """Apply the दरिद्रा vārttika before the supported आर्धधातुक affixes."""

    chapter = quarter = number = 0
    text = "दरिद्रातेरार्धधातुके विवक्षित आलोपो वाच्यः"
    source_url = ShnabhyastayorAtah.source_url

    def __init__(self, *, intended_affix: str | None = None) -> None:
        self.intended_affix = intended_affix

    @property
    def sutra_id(self) -> str:
        return "varttika.daridra-aa-lopa"

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        groups = {group.ref: group for group in state.groups}
        attached = {link.base for link in state.attachments}
        supported_bases = {
            link.base
            for link in state.attachments
            if (affix := groups[link.affix].pratyaya) is not None
            and affix.aupadeshika in {"तुमुन्", "तव्य", "तव्यत्", "अनीयर्"}
            and any(
                fact.name == "आर्धधातुक" for fact in state.designations_for(link.affix)
            )
            and state.visible_varnas(groups[link.affix])
        }
        return tuple(
            (part[-1].ref,)
            for group in state.groups
            if (entry := group.dhatu_adesha or group.dhatupatha_entry) is not None
            and entry.base_index == "02.0068"
            and any(f.name == "अभ्यस्त" for f in state.designations_for(group.ref))
            and (
                group.ref in supported_bases
                or (self.intended_affix and group.ref not in attached)
            )
            and (part := state.visible_varnas(group))
            and part[-1].sound == "आ"
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "An आर्धधातुक affix is intended. The vārttika on 6.4.112 elides the final आ of दरिद्रा."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("6.4.112", "1.1.60"),
        )
