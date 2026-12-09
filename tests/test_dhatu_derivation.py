"""Audit whether the installed इत् rules reduce every taught root correctly."""

from unittest import TestCase

from audit import DhatuAudit, audit_dhatupatha, derive_dhatu
from dhatupatha import load_dhatupatha


def _format_mismatches(audit: DhatuAudit, limit: int = 20) -> str:
    checked = audit.checked
    mismatches = audit.mismatches
    lines = [
        f"Checked {checked} dhātus; excluded "
        f"{len(audit.excluded_records)} gaṇasūtra records; "
        f"{len(mismatches)} dhātus do not match."
    ]
    for mismatch in mismatches[:limit]:
        rules = ", ".join(mismatch.applied_sutras) or "(no rules applied)"
        lines.append(
            f"{mismatch.entry.base_index} {mismatch.entry.aupadeshika}: "
            f"got {mismatch.actual}, expected {mismatch.expected}; "
            f"rules: {rules}; stopped: {mismatch.stop_reason.value}"
        )
    if len(mismatches) > limit:
        lines.append(f"... and {len(mismatches) - limit} more mismatches")
    return "\n".join(lines)


class DhatuDerivationAuditTest(TestCase):
    def test_removes_vowel_it_from_edh(self) -> None:
        entry = next(root for root in load_dhatupatha() if root.base_index == "01.0002")
        actual, trace, _ = derive_dhatu(entry)

        self.assertEqual(actual, entry.dhatu)
        self.assertEqual(
            [step.sutra for step in trace],
            ["1.3.1", "1.3.2", "1.3.9"],
        )

    def test_removes_prefix_and_final_it_from_kr(self) -> None:
        entry = next(root for root in load_dhatupatha() if root.base_index == "08.0010")
        actual, trace, _ = derive_dhatu(entry)

        self.assertNotIn("डु", actual)
        self.assertNotIn("ञ्", actual)
        self.assertEqual(
            [step.sutra for step in trace],
            ["1.3.1", "1.3.3", "1.3.5", "1.3.9", "1.3.9"],
        )

    def test_entire_dhatupatha_matches_listed_dhatu(self) -> None:
        audit = audit_dhatupatha()

        if audit.mismatches:
            self.fail(_format_mismatches(audit))
