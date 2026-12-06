"""State and trace records for a grammatical derivation."""

from dataclasses import dataclass
from enum import Enum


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


@dataclass(frozen=True, slots=True)
class VarnaGroup:
    ref: ElementRef
    members: tuple[ElementRef, ...]
    original_form: str
    elision: LopaKind | None = None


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
