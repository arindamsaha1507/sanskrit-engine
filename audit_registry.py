"""Extensible, source-backed form audits independent of their Streamlit page."""

import json
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path
from unicodedata import normalize

from audit import derive_dhatu
from derivation_options import (
    krtya_rules,
    tavya_rules,
    tumun_rules,
    verbal_derivation_state,
)
from dhatupatha import (
    REQUIRED_UPASARGA_SOURCE,
    REQUIRED_UPASARGAS,
    Dhatu,
    load_dhatupatha,
)
from render import render_varnas
from resolver import DerivationResult, StopReason, derive
from sutra import Sutra
from sutras.adhyaya_03.pada_01.sutra_102 import VAH_PRAPANE, VAHYA_SENSE
from sutras.adhyaya_03.pada_01.sutra_103 import ARYA_ROOTS

REFERENCE_PATH = Path(__file__).with_name("data") / "tumun-reference.json"
TAVYA_REFERENCE_PATH = REFERENCE_PATH.with_name("tavya-reference.json")
ANIIYAR_REFERENCE_PATH = REFERENCE_PATH.with_name("aniiyar-reference.json")
YAT_REFERENCE_PATH = REFERENCE_PATH.with_name("yat-reference.json")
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
    reference_notes: Callable[[], dict[str, str]] = lambda: {}
    reference_path: Path | None = None


@dataclass(frozen=True)
class AuditRow:
    entry: Dhatu
    expected: tuple[str, ...]
    actual: str
    status: str
    rules: tuple[str, ...] = ()
    stopped: str = ""
    error: str = ""
    reference_note: str = ""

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
            "Reference note": self.reference_note,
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


def reference_forms(path: Path) -> dict[str, tuple[str, ...]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return {index: tuple(forms) for index, forms in data["forms"].items()}


def reference_notes(path: Path) -> dict[str, str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    notes = {
        index: override["note"] + " Source: " + override["source_url"]
        for index, override in data.get("overrides", {}).items()
    }
    for index, prefix in REQUIRED_UPASARGAS.items():
        prefix_note = f"Derive with the Dhātupāṭha prefix {prefix}. Source: {REQUIRED_UPASARGA_SOURCE}"
        notes[index] = " ".join(filter(None, (notes.get(index), prefix_note)))
    return notes


def tumun_references() -> dict[str, tuple[str, ...]]:
    return reference_forms(REFERENCE_PATH)


def tumun_reference_notes() -> dict[str, str]:
    return reference_notes(REFERENCE_PATH)


def _dhatu_form(entry: Dhatu) -> DerivedForm:
    actual, steps, stopped = derive_dhatu(entry)
    return DerivedForm(actual, tuple(s.sutra for s in steps), stopped.value)


def _verbal_form(entry: Dhatu, rules: tuple[Sutra, ...]) -> DerivedForm:
    return _render_derivation(derive(verbal_derivation_state(entry), rules))


def _tavyat_form(entry: Dhatu) -> DerivedForm:
    result = derive(verbal_derivation_state(entry), tavya_rules("तव्यत्"))
    if result.stop_reason is StopReason.SETTLED:
        affix = next(
            (
                group
                for group in result.state.groups
                if group.pratyaya is not None
                and group.pratyaya.aupadeshika == "तव्यत्"
                and group.pratyaya.introduced_by == "3.1.96"
            ),
            None,
        )
        if affix is None:
            raise ValueError("3.1.96 did not introduce तव्यत्.")
        marker = affix.members[-1]
        if not (
            any(
                v.ref == marker and v.sound == "त्" and v.lupta
                for v in result.state.varnas
            )
            and any(
                f.name == "इत्" and f.sutra == "1.3.3"
                for f in result.state.designations_for(marker)
            )
            and any(
                step.sutra == "1.3.9" and marker in step.targets
                for step in result.steps
            )
        ):
            raise ValueError("The final त् did not receive इत्-संज्ञा and undergo लोप.")
    return _render_derivation(result)


def _yat_form(entry: Dhatu) -> DerivedForm:
    # The export compares spelling alone. Both senses of 3.1.103 give अर्य.
    sense = "स्वामिन्" if entry.base_index in ARYA_ROOTS else None
    if entry.base_index == VAH_PRAPANE:
        sense = VAHYA_SENSE
    result = derive(verbal_derivation_state(entry), krtya_rules("यत्", sense=sense))
    form = _render_derivation(result)
    if not any(
        group.pratyaya is not None
        and group.pratyaya.aupadeshika == "यत्"
        and result.state.visible_varnas(group)
        for group in result.state.groups
    ):
        # Root preparation can settle without producing a यत् stem.
        return DerivedForm("", form.rules, form.stopped)
    return form


def _render_derivation(result: DerivationResult) -> DerivedForm:
    return DerivedForm(
        render_varnas(result.state.visible_varnas()),
        tuple(s.sutra for s in result.steps),
        result.stop_reason.value,
    )


AUDITS = {
    "dhatu": AuditDefinition(
        "Dhātu preparation",
        "Compare prepared roots with their listed Dhātupāṭha forms before affix introduction and the लत्व of कृप्.",
        f"https://github.com/ashtadhyayi-com/data/blob/{SOURCE_COMMIT}/dhatu/data.txt",
        lambda: {entry.base_index: (entry.dhatu,) for entry in load_dhatupatha()},
        _dhatu_form,
    ),
    "tumun": AuditDefinition(
        "तुमुन् forms",
        "Compare purpose-infinitive derivations with reference तुमुन् forms. Listed alternatives are accepted. Further इट् exceptions and later rules remain to be implemented.",
        "https://ashtadhyayi.com/dhatu/01.0023?tab=krut",
        tumun_references,
        lambda entry: _verbal_form(entry, tumun_rules()),
        tumun_reference_notes,
        REFERENCE_PATH,
    ),
    "tavya": AuditDefinition(
        "तव्य stems",
        "Compare derived तव्य stems with the published reference stems. Listed alternatives are accepted.",
        "https://ashtadhyayi.com/dhatu/01.0023?tab=krut",
        lambda: reference_forms(TAVYA_REFERENCE_PATH),
        lambda entry: _verbal_form(entry, tavya_rules()),
        lambda: reference_notes(TAVYA_REFERENCE_PATH),
        TAVYA_REFERENCE_PATH,
    ),
    "tavyat": AuditDefinition(
        "तव्यत् stems",
        "Check the final त् marker and compare the resulting unaccented stems with the published तव्य references. The export has a shared spelling baseline and supplies no separate तव्यत् accents.",
        "https://ashtadhyayi.com/dhatu/01.0023?tab=krut",
        lambda: reference_forms(TAVYA_REFERENCE_PATH),
        _tavyat_form,
        lambda: reference_notes(TAVYA_REFERENCE_PATH),
        TAVYA_REFERENCE_PATH,
    ),
    "aniiyar": AuditDefinition(
        "अनीयर् stems",
        "Compare derived unaccented stems with the pinned अनीयर् export. Listed alternatives are accepted.",
        "https://ashtadhyayi.com/dhatu/01.0023?tab=krut",
        lambda: reference_forms(ANIIYAR_REFERENCE_PATH),
        lambda entry: _verbal_form(entry, krtya_rules("अनीयर्")),
        lambda: reference_notes(ANIIYAR_REFERENCE_PATH),
        ANIIYAR_REFERENCE_PATH,
    ),
    "yat": AuditDefinition(
        "यत् stems",
        "Compare derived unaccented यत् stems with the pinned Vidyut export. "
        "Listed alternatives are accepted. A blank derived form means the engine "
        "produced no visible यत् affix.",
        "https://ashtadhyayi.com/dhatu/01.0001?tab=krut",
        lambda: reference_forms(YAT_REFERENCE_PATH),
        _yat_form,
        lambda: reference_notes(YAT_REFERENCE_PATH),
        YAT_REFERENCE_PATH,
    ),
}


def run_audit(audit_id: str, entries: Iterable[Dhatu] | None = None) -> AuditResult:
    definition = AUDITS[audit_id]
    references = definition.references()
    notes = definition.reference_notes()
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
                    entry,
                    expected,
                    result.actual,
                    status,
                    result.rules,
                    result.stopped,
                    reference_note=notes.get(entry.base_index, ""),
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
                    reference_note=notes.get(entry.base_index, ""),
                )
            )
    return AuditResult(audit_id, tuple(rows))
