"""Check whether the installed rules reduce each aupadeśika form to its dhātu."""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from dhatupatha import Dhatu, load_dhatupatha
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState, Step
from sutras import SOURCE_RULES, SUTRAS, VARTTIKAS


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
    """Audit the listed root before pratyaya introduction and कृप् लत्व."""
    rules = tuple(
        rule
        for rule in (*SUTRAS.values(), *VARTTIKAS.values(), *SOURCE_RULES.values())
        if not rule.introduces_pratyaya and rule.sutra_id != "8.2.18"
    )
    result = derive(DerivationState.from_forms(entry), rules)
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


SNAPSHOT_PATH = Path(__file__).with_name("data") / "audit-mismatches.json"


def snapshot(audit: DhatuAudit) -> dict[str, Any]:
    """Describe the audit in a stable form that diffs cleanly under version control."""
    return {
        "checked": audit.checked,
        "excluded_ganasutras": len(audit.excluded_records),
        "mismatches": [
            {
                "index": mismatch.entry.base_index,
                "gana": mismatch.entry.gana,
                "aupadeshika": mismatch.entry.aupadeshika,
                "expected": mismatch.expected,
                "derived": mismatch.actual,
                "rules": list(mismatch.applied_sutras),
                "stopped": mismatch.stop_reason.value,
            }
            for mismatch in audit.mismatches
        ],
    }


def load_snapshot(path: Path = SNAPSHOT_PATH) -> dict[str, Any]:
    with path.open(encoding="utf-8") as source:
        return json.load(source)


def write_snapshot(path: Path = SNAPSHOT_PATH) -> None:
    text = json.dumps(snapshot(audit_dhatupatha()), ensure_ascii=False, indent=2)
    path.write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    write_snapshot()
