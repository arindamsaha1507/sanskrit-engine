"""Check whether the installed rules reduce each aupadeśika form to its dhātu."""

from dataclasses import dataclass

from dhatupatha import Dhatu, load_dhatupatha
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState, Step


@dataclass(frozen=True, slots=True)
class DhatuMismatch:
    entry: Dhatu
    expected: str
    actual: str
    applied_sutras: tuple[str, ...]
    stop_reason: StopReason


@dataclass(frozen=True, slots=True)
class DhatuAudit:
    total_records: int
    excluded_records: tuple[Dhatu, ...]
    mismatches: tuple[DhatuMismatch, ...]

    @property
    def checked(self) -> int:
        return self.total_records - len(self.excluded_records)


def derive_dhatu(entry: Dhatu) -> tuple[str, tuple[Step, ...], StopReason]:
    """Run the same registered-rule resolver used by the app for one root."""
    result = derive(DerivationState.from_forms(entry))
    root = next(
        group for group in result.state.groups if group.dhatupatha_entry == entry
    )
    actual = render_varnas(result.state.visible_varnas(root))
    return actual, result.steps, result.stop_reason


def audit_dhatupatha() -> DhatuAudit:
    """Audit dhātu entries and identify non-root gaṇasūtra records separately."""
    entries = load_dhatupatha()
    excluded = tuple(entry for entry in entries if "ganasutra" in entry.tags)
    mismatches = []
    for entry in entries:
        if "ganasutra" in entry.tags:
            continue
        actual, trace, stop_reason = derive_dhatu(entry)
        if actual != entry.dhatu:
            mismatches.append(
                DhatuMismatch(
                    entry=entry,
                    expected=entry.dhatu,
                    actual=actual,
                    applied_sutras=tuple(step.sutra for step in trace),
                    stop_reason=stop_reason,
                )
            )
    return DhatuAudit(len(entries), excluded, tuple(mismatches))
