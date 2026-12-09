"""Audit whether the installed इत् rules reduce every taught root correctly."""

from unittest import TestCase

from audit import (
    DhatuAudit,
    audit_dhatupatha,
    derive_dhatu,
    load_snapshot,
    snapshot,
)
from dhatupatha import load_dhatupatha
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState
from sutras import SUTRAS
from sutras.adhyaya_01.pada_01.sutra_047 import MidachoNtyatParah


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

    def test_idito_num_inserts_after_last_vowel(self) -> None:
        entry = next(root for root in load_dhatupatha() if root.base_index == "01.0011")
        _, trace, _ = derive_dhatu(entry)

        self.assertEqual(
            [step.sutra for step in trace[:4]], ["1.3.1", "1.3.2", "1.3.9", "7.1.58"]
        )
        inserted = trace[3]
        self.assertEqual(render_varnas(inserted.after.visible_varnas()), entry.dhatu)
        self.assertEqual(inserted.supporting_sutras, ("1.1.47",))

    def test_midacho_ntyat_parah_only_places_the_augment(self) -> None:
        entry = next(root for root in load_dhatupatha() if root.base_index == "01.0011")
        state = DerivationState.from_forms(entry)
        group = state.groups[0]
        rule = SUTRAS["1.1.47"]

        self.assertEqual(rule.apply(state), ())
        before = MidachoNtyatParah.anchor(state, group)
        self.assertIsNotNone(before)
        self.assertEqual(before.sound if before else None, "इ")

        elided = derive(state, [SUTRAS[i] for i in ("1.3.1", "1.3.2", "1.3.9")]).state
        after = MidachoNtyatParah.anchor(elided, elided.groups[0])
        self.assertEqual(after.sound if after else None, "अ")
        self.assertIsNone(
            MidachoNtyatParah.anchor(DerivationState.from_forms("ष्"), state.groups[0])
        )

    def test_idito_num_skips_roots_without_an_it_i(self) -> None:
        for index in ("01.0002", "01.1143"):
            with self.subTest(index=index):
                entry = next(r for r in load_dhatupatha() if r.base_index == index)
                _, trace, _ = derive_dhatu(entry)
                self.assertNotIn("7.1.58", [step.sutra for step in trace])

    def test_stu_assimilation_in_both_directions(self) -> None:
        cases = {
            ("प्रश्न्", "8.4.40"): "प्रश्ञ्",
            ("यज्न्", "8.4.40"): "यज्ञ्",
            ("तत्श्", "8.4.40"): "तच्श्",
            ("इष्त्", "8.4.41"): "इष्ट्",
            ("त्ट्", "8.4.41"): "ट्ट्",
            ("न्ण्", "8.4.41"): "ण्ण्",
            ("पन्श्", "8.3.24"): "पंश्",
            ("पम्श्", "8.3.24"): "पंश्",
        }
        for (form, sutra_id), expected in cases.items():
            with self.subTest(form=form):
                state = DerivationState.from_forms(form)
                result = derive(state)
                self.assertIn(sutra_id, [step.sutra for step in result.steps])
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)

    def test_anusvara_blocks_stu_assimilation_before_a_jhal(self) -> None:
        result = derive(DerivationState.from_forms("न्ज्"))
        self.assertEqual(render_varnas(result.state.visible_varnas()), "ञ्ज्")
        self.assertEqual([step.sutra for step in result.steps], ["8.3.24", "8.4.58"])

    def test_parasavarna_follows_the_next_sound(self) -> None:
        cases = {"पंत्": "पन्त्", "पंब्": "पम्ब्", "कंच्": "कञ्च्", "गंड्": "गण्ड्"}
        for form, expected in cases.items():
            with self.subTest(form=form):
                result = derive(DerivationState.from_forms(form))
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)
                self.assertEqual([s.sutra for s in result.steps], ["8.4.58"])

    def test_parasavarna_leaves_anusvara_before_sibilants_and_h(self) -> None:
        for form in ("पंश्", "पंस्", "पंह्", "पं"):
            with self.subTest(form=form):
                result = derive(DerivationState.from_forms(form))
                self.assertEqual(result.steps, ())

    def test_labial_result_is_not_reduced_to_anusvara_again(self) -> None:
        result = derive(DerivationState.from_forms("म्प्"))
        self.assertEqual(render_varnas(result.state.visible_varnas()), "म्प्")
        self.assertEqual(result.stop_reason, StopReason.SETTLED)

    def test_tripadi_waits_for_earlier_rules(self) -> None:
        # The म् only precedes the इत् ष्, which is elided first, so it stays.
        entry = next(root for root in load_dhatupatha() if root.base_index == "01.0510")
        actual, trace, stop = derive_dhatu(entry)
        self.assertEqual(stop, StopReason.SETTLED)
        self.assertEqual(actual, entry.dhatu)
        self.assertNotIn("8.3.24", [step.sutra for step in trace])

    def test_stu_assimilation_ignores_distant_sounds(self) -> None:
        result = derive(DerivationState.from_forms("सत्"))
        self.assertFalse({"8.4.40", "8.4.41"} & {step.sutra for step in result.steps})

    def test_root_initial_substitutions(self) -> None:
        cases = {
            "01.0018": ("6.1.64", "स्वद्"),
            "01.0056": ("6.1.65", "नद्"),
            "01.0049": ("6.1.64", "सिध्"),
        }
        for index, (sutra_id, expected) in cases.items():
            with self.subTest(index=index):
                entry = next(r for r in load_dhatupatha() if r.base_index == index)
                actual, trace, _ = derive_dhatu(entry)
                self.assertIn(sutra_id, [step.sutra for step in trace])
                self.assertEqual(actual, expected)

    def test_retained_initial_s_in_exceptional_roots(self) -> None:
        for index in ("01.0105", "01.0114", "01.0641"):
            with self.subTest(index=index):
                entry = next(r for r in load_dhatupatha() if r.base_index == index)
                actual, trace, _ = derive_dhatu(entry)
                self.assertNotIn("6.1.64", [step.sutra for step in trace])
                self.assertEqual(actual, entry.dhatu)

    def test_conditioned_tavarga_reverts_with_initial_s(self) -> None:
        entry = next(r for r in load_dhatupatha() if r.base_index == "01.0199")
        actual, trace, _ = derive_dhatu(entry)
        self.assertEqual((entry.aupadeshika, actual), ("ष्टुचँ", "स्तुच्"))
        self.assertIn("6.1.64", [step.sutra for step in trace])

    def test_recorded_mismatches_are_current(self) -> None:
        self.assertEqual(
            load_snapshot(),
            snapshot(audit_dhatupatha()),
            "Run `uv run python -m audit` to refresh data/audit-mismatches.json.",
        )

    def test_entire_dhatupatha_matches_listed_dhatu(self) -> None:
        audit = audit_dhatupatha()

        if audit.mismatches:
            self.fail(_format_mismatches(audit))
