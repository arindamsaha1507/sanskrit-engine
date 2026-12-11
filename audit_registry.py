"""Extensible, source-backed form audits independent of their Streamlit page."""

import json
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path
from unicodedata import normalize

from audit import derive_dhatu
from derivation_options import tumun_rules
from dhatupatha import Dhatu, load_dhatupatha
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState

REFERENCE_PATH = Path(__file__).with_name("data") / "tumun-reference.json"
SOURCE_COMMIT = "1ad4bfdf66bf73763e4be689d37382e46288bfe4"


@dataclass(frozen=True)
class DerivedForm:
    actual: str
    rules: tuple[str, ...]
    stopped: str


@dataclass(frozen=True)
class AuditDefinition:
    title: str
    description: str
    source_url: str
    references: Callable[[], dict[str, tuple[str, ...]]]
    derive: Callable[[Dhatu], DerivedForm]


@dataclass(frozen=True)
class AuditRow:
    entry: Dhatu
    expected: tuple[str, ...]
    actual: str
    status: str
    rules: tuple[str, ...] = ()
    stopped: str = ""
    error: str = ""

    def as_record(self) -> dict[str, str | int]:
        return {
            "Index": self.entry.base_index,
            "Gaṇa": self.entry.gana,
            "Dhātu": self.entry.dhatu,
            "Aupadeśika": self.entry.aupadeshika,
            "Expected": " / ".join(self.expected),
            "Derived": self.actual,
            "Status": self.status,
            "Stopped": self.stopped,
            "Rules applied": ", ".join(self.rules),
            "Error": self.error,
        }


@dataclass(frozen=True)
class AuditResult:
    audit_id: str
    rows: tuple[AuditRow, ...]

    def count(self, status: str) -> int:
        return sum(row.status == status for row in self.rows)

    @property
    def checked(self) -> int:
        return sum(bool(row.expected) and row.status != "Excluded" for row in self.rows)


def tumun_references() -> dict[str, tuple[str, ...]]:
    data = json.loads(REFERENCE_PATH.read_text(encoding="utf-8"))
    return {index: tuple(forms) for index, forms in data["forms"].items()}


def _dhatu_form(entry: Dhatu) -> DerivedForm:
    actual, steps, stopped = derive_dhatu(entry)
    return DerivedForm(actual, tuple(s.sutra for s in steps), stopped.value)


def _tumun_form(entry: Dhatu) -> DerivedForm:
    result = derive(DerivationState.from_forms(entry), tumun_rules())
    return DerivedForm(
        render_varnas(result.state.visible_varnas()),
        tuple(s.sutra for s in result.steps),
        result.stop_reason.value,
    )


AUDITS = {
    "dhatu": AuditDefinition(
        "Dhātu preparation",
        "Compare prepared roots with their listed Dhātupāṭha forms. Affix introduction is excluded.",
        f"https://github.com/ashtadhyayi-com/data/blob/{SOURCE_COMMIT}/dhatu/data.txt",
        lambda: {entry.base_index: (entry.dhatu,) for entry in load_dhatupatha()},
        _dhatu_form,
    ),
    "tumun": AuditDefinition(
        "तुमुन् forms",
        "Compare purpose-infinitive derivations with reference तुमुन् forms. Listed alternatives are accepted. Further इट् exceptions and later rules remain to be implemented.",
        f"https://github.com/ashtadhyayi-com/data/blob/{SOURCE_COMMIT}/dhatu/dhatuforms_krut.txt",
        tumun_references,
        _tumun_form,
    ),
}


def run_audit(audit_id: str, entries: Iterable[Dhatu] | None = None) -> AuditResult:
    definition = AUDITS[audit_id]
    references = definition.references()
    rows = []
    for entry in load_dhatupatha() if entries is None else entries:
        if "ganasutra" in entry.tags:
            rows.append(AuditRow(entry, (), "", "Excluded"))
            continue
        expected = references.get(entry.base_index, ())
        try:
            result = definition.derive(entry)
            if result.stopped != StopReason.SETTLED.value:
                status = "Unresolved"
            elif not expected:
                status = "No reference"
            elif normalize("NFC", result.actual) in {
                normalize("NFC", form) for form in expected
            }:
                status = "Matching"
            else:
                status = "Mismatching"
            rows.append(
                AuditRow(
                    entry, expected, result.actual, status, result.rules, result.stopped
                )
            )
        except Exception as error:
            # One unsupported input must not hide the rest of a corpus audit.
            rows.append(
                AuditRow(
                    entry,
                    expected,
                    "",
                    "Error",
                    error=f"{type(error).__name__}: {error}",
                )
            )
    return AuditResult(audit_id, tuple(rows))
