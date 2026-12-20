"""State and trace records for a grammatical derivation."""

import re
from dataclasses import dataclass, field, replace
from enum import Enum

from akshara.varnakaarya import get_vinyaasa  # type: ignore[import-not-found, import-untyped]

from dhatupatha import Dhatu
from pratipadika import Pratipadika
from pratyaya import Pratyaya

_SVARA_MARKS = "॒॑᳚᳛"
_VARNA_ANNOTATIONS = re.compile(f"([{_SVARA_MARKS}ँ३]+)")


@dataclass(frozen=True, slots=True)
class ElementRef:
    """Identify one occurrence or group within a derivation."""

    id: int


class LopaKind(Enum):
    LOPA = "लोप"
    LUK = "लुक्"
    SHLU = "श्लु"
    LUP = "लुप्"


@dataclass(frozen=True, slots=True)
class Varna:
    ref: ElementRef
    sound: str
    # Pitch and nasality remain separate from the identity of the occurrence.
    svara: str | None = None
    nasalized: bool = False
    lupta: bool = False
    # (rule, previous sound) for tripādī substitutions, in application order.
    sound_history: tuple[tuple[str, str], ...] = ()
    # The exact affix occurrence that caused the current vowel grade (6.1.80).
    grade_affix: ElementRef | None = None


def _parse_varnas(form: str, first_id: int) -> tuple[Varna, ...]:
    """Use Akshara to split the spelling, then attach its written annotations."""
    varnas: list[Varna] = []
    for index, part in enumerate(_VARNA_ANNOTATIONS.split(form)):
        if not part:
            continue
        if index % 2 == 0:
            try:
                sounds = get_vinyaasa(part)
            except AssertionError as error:
                raise ValueError(f"Cannot split form {form!r}: {error}") from error
            for sound in sounds:
                # Avagraha marks a written boundary, rather than a varṇa.
                if sound == "ऽ":
                    continue
                if not (sound[0].isalpha() or sound in {"ं", "ः"}):
                    raise ValueError(f"Expected a वर्ण in {form!r}, got {sound!r}.")
                varnas.append(Varna(ElementRef(first_id + len(varnas)), sound))
            continue

        if not varnas:
            raise ValueError(f"Annotation without a preceding varṇa in {form!r}.")
        last = varnas[-1]
        svara = "".join(mark for mark in part if mark in _SVARA_MARKS)
        varnas[-1] = replace(
            last,
            sound=last.sound + ("३" if "३" in part else ""),
            svara=svara or last.svara,
            nasalized="ँ" in part or last.nasalized,
        )
    return tuple(varnas)


@dataclass(frozen=True, slots=True)
class VarnaGroup:
    ref: ElementRef
    members: tuple[ElementRef, ...]
    original_form: str
    elision: LopaKind | None = None
    dhatupatha_entry: Dhatu | None = None
    pratyaya: Pratyaya | None = None
    pratipadika: Pratipadika | None = None
    components: tuple[ElementRef, ...] = ()
    dhatu_adesha: Dhatu | None = None
    # Final retained sound of a taught affix at the close of उपदेश.
    upadesha_final: str | None = None


@dataclass(frozen=True, slots=True)
class Designation:
    bearer: ElementRef
    name: str
    sutra: str


def _source_designations(group: VarnaGroup) -> tuple[Designation, ...]:
    if group.pratipadika is not None:
        return (Designation(group.ref, "प्रातिपदिक", "0.0.0"),)
    if group.dhatupatha_entry is None and group.pratyaya is None:
        return ()
    names = ["उपदेश"]
    if group.pratyaya is not None:
        names.append("प्रत्यय")
        if group.pratyaya.vibhakti is True:
            names.append("विभक्ति")
        if group.pratyaya.taddhita is True:
            names.append("तद्धित")
    return tuple(Designation(group.ref, name, "0.0.0") for name in names)


@dataclass(frozen=True, slots=True)
class Attachment:
    base: ElementRef
    affix: ElementRef
    # Preserve the base ending at affix introduction for उपदेश-time conditions.
    base_final: Varna | None = None


@dataclass(frozen=True, slots=True)
class DerivationState:
    varnas: tuple[Varna, ...]
    groups: tuple[VarnaGroup, ...] = ()
    designations: tuple[Designation, ...] = ()
    attachments: tuple[Attachment, ...] = ()
    tripadi_started: bool = False

    @classmethod
    def from_forms(
        cls, *forms: str | Dhatu | Pratyaya | Pratipadika
    ) -> "DerivationState":
        """Build one group per spelling, Dhātupāṭha entry, or taught affix."""
        varnas: list[Varna] = []
        spans = []
        for item in forms:
            form = item if isinstance(item, str) else item.aupadeshika
            if not form or any(ch.isspace() for ch in form):
                raise ValueError(f"Expected one Devanagari form, got {form!r}.")
            members = _parse_varnas(form, len(varnas))
            if not members:
                raise ValueError(f"No वर्णs in form {form!r}.")
            if isinstance(item, Dhatu):
                for position, sound in (*item.pronunciation_only, *item.citation_only):
                    if (
                        position < 0
                        or position >= len(members)
                        or members[position].sound != sound
                    ):
                        raise ValueError(
                            f"Invalid source annotation for {form!r}: "
                            f"position {position}, sound {sound!r}."
                        )
            spans.append((form, tuple(varna.ref for varna in members), item))
            varnas.extend(members)
        groups = tuple(
            VarnaGroup(
                ElementRef(group_id),
                members,
                form,
                dhatupatha_entry=item if isinstance(item, Dhatu) else None,
                pratyaya=item if isinstance(item, Pratyaya) else None,
                pratipadika=item if isinstance(item, Pratipadika) else None,
            )
            for group_id, (form, members, item) in enumerate(spans, start=len(varnas))
        )
        designations = tuple(
            fact for group in groups for fact in _source_designations(group)
        )
        designations += tuple(
            Designation(group.members[position], "उच्चारणार्थ", "source.pronunciation")
            for group in groups
            if group.dhatupatha_entry is not None
            for position, _ in group.dhatupatha_entry.pronunciation_only
        )
        designations += tuple(
            Designation(group.members[position], "निर्देशार्थ", "source.citation")
            for group in groups
            if group.dhatupatha_entry is not None
            for position, _ in group.dhatupatha_entry.citation_only
        )
        return cls(tuple(varnas), groups, designations)

    def visible_varnas(self, group: VarnaGroup | None = None) -> tuple[Varna, ...]:
        """Project the visible sequence, optionally within a particular group."""
        hidden_members = {
            member
            for span in self.groups
            if span.elision is not None
            for member in span.members
        }
        members = frozenset(group.members) if group is not None else None
        return tuple(
            varna
            for varna in self.varnas
            if not varna.lupta
            and varna.ref not in hidden_members
            and (members is None or varna.ref in members)
        )

    def designations_for(self, bearer: ElementRef) -> tuple[Designation, ...]:
        """Return designations assigned directly to the given bearer."""
        return tuple(fact for fact in self.designations if fact.bearer == bearer)

    def attach_pratyaya(self, base: VarnaGroup, affix: Pratyaya) -> "DerivationState":
        """Insert a taught affix after its base, allocating fresh occurrence IDs."""
        if base not in self.groups or not base.members:
            raise ValueError("The affix requires an existing nonempty base group.")
        next_id = 1 + max(
            [v.ref.id for v in self.varnas] + [g.ref.id for g in self.groups]
        )
        new_varnas = _parse_varnas(affix.aupadeshika, next_id)
        group = VarnaGroup(
            ElementRef(next_id + len(new_varnas)),
            tuple(v.ref for v in new_varnas),
            affix.aupadeshika,
            pratyaya=affix,
        )
        at = 1 + max(i for i, v in enumerate(self.varnas) if v.ref in base.members)
        group_at = self.groups.index(base) + 1
        return replace(
            self,
            varnas=(*self.varnas[:at], *new_varnas, *self.varnas[at:]),
            groups=(*self.groups[:group_at], group, *self.groups[group_at:]),
            designations=self.designations
            + tuple(
                replace(fact, sutra=affix.introduced_by)
                for fact in _source_designations(group)
                if fact.name != "प्रत्यय"
            ),
            attachments=(
                *self.attachments,
                Attachment(
                    base.ref,
                    group.ref,
                    self.visible_varnas(base)[-1]
                    if self.visible_varnas(base)
                    else None,
                ),
            ),
        )


@dataclass(frozen=True, slots=True)
class RuleExplanation:
    sutra: str
    reason: str
    summary: str | None = None


@dataclass(frozen=True, slots=True)
class BlockedApplication:
    sutra: str
    targets: tuple[ElementRef, ...]
    explanation: RuleExplanation | None = field(default=None, compare=False)


@dataclass(frozen=True, slots=True)
class Step:
    sutra: str
    before: DerivationState
    after: DerivationState
    targets: tuple[ElementRef, ...]
    reason: str
    supporting_sutras: tuple[str, ...] = ()
    blocked_sutra: str | None = None
    blocked_applications: tuple[BlockedApplication, ...] = ()
    rule_explanations: tuple[RuleExplanation, ...] = ()
