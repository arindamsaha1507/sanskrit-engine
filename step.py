"""State and trace records for a grammatical derivation."""

import re
from dataclasses import dataclass, replace
from enum import Enum

from akshara.varnakaarya import get_vinyaasa  # type: ignore[import-not-found, import-untyped]

from dhatupatha import Dhatu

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


@dataclass(frozen=True, slots=True)
class Designation:
    bearer: ElementRef
    name: str
    sutra: str


@dataclass(frozen=True, slots=True)
class Attachment:
    base: ElementRef
    affix: ElementRef


@dataclass(frozen=True, slots=True)
class DerivationState:
    varnas: tuple[Varna, ...]
    groups: tuple[VarnaGroup, ...] = ()
    designations: tuple[Designation, ...] = ()
    attachments: tuple[Attachment, ...] = ()

    @classmethod
    def from_forms(cls, *forms: str | Dhatu) -> "DerivationState":
        """Build one group per spelling or selected Dhātupāṭha entry."""
        varnas: list[Varna] = []
        spans = []
        for item in forms:
            entry = item if isinstance(item, Dhatu) else None
            form = item.aupadeshika if isinstance(item, Dhatu) else item
            if not form or any(ch.isspace() for ch in form):
                raise ValueError(f"Expected one Devanagari form, got {form!r}.")
            members = _parse_varnas(form, len(varnas))
            if not members:
                raise ValueError(f"No वर्णs in form {form!r}.")
            spans.append((form, tuple(varna.ref for varna in members), entry))
            varnas.extend(members)
        groups = tuple(
            VarnaGroup(ElementRef(group_id), members, form, dhatupatha_entry=entry)
            for group_id, (form, members, entry) in enumerate(spans, start=len(varnas))
        )
        designations = tuple(
            Designation(group.ref, "उपदेश", "0.0.0")
            for group in groups
            if group.dhatupatha_entry is not None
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


@dataclass(frozen=True, slots=True)
class Step:
    sutra: str
    before: DerivationState
    after: DerivationState
    targets: tuple[ElementRef, ...]
    reason: str
    supporting_sutras: tuple[str, ...] = ()
