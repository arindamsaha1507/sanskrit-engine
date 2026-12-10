"""Audit whether the installed इत् rules reduce every taught root correctly."""

from dataclasses import replace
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
from step import DerivationState, Designation
from sutras import SUTRAS
from sutras.adhyaya_01.pada_01.sutra_047 import MidachoNtyatParah
from sutras.adhyaya_01.pada_01.sutra_065 import AloNtyatPurvaUpadha
from sutras.adhyaya_01.pada_02.sutra_027 import UkaloJjhrasvaDirghaplutah
from sutras.adhyaya_08.pada_02.sutra_001 import PurvatraAsiddham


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

    def test_explicit_pronunciation_only_vowel_is_not_it(self) -> None:
        entry = next(r for r in load_dhatupatha() if r.base_index == "02.0007")
        actual, trace, stop = derive_dhatu(entry)
        self.assertEqual((actual, stop), ("चक्ष्", StopReason.SETTLED))
        omitted = next(step for step in trace if step.sutra == "source.pronunciation")
        (vowel,) = omitted.targets
        self.assertIn("उच्चारणार्थ", omitted.reason)
        self.assertFalse(
            any(
                fact.bearer == vowel and fact.name == "इत्"
                for fact in omitted.after.designations
            )
        )
        self.assertIn("1.3.3", [step.sutra for step in trace])
        self.assertIn("1.3.9", [step.sutra for step in trace])

    def test_pronunciation_only_is_not_inferred_from_spelling(self) -> None:
        entry = next(r for r in load_dhatupatha() if r.base_index == "02.0007")
        actual, trace, _ = derive_dhatu(replace(entry, pronunciation_only=()))
        self.assertEqual(actual, "चक्षि")
        self.assertNotIn("source.pronunciation", [step.sutra for step in trace])
        with self.assertRaises(ValueError):
            DerivationState.from_forms(replace(entry, pronunciation_only=((3, "इ"),)))

    def test_explicit_pronunciation_only_nasal_vowel_is_not_it(self) -> None:
        entry = next(r for r in load_dhatupatha() if r.base_index == "02.0007")
        state = DerivationState.from_forms(replace(entry, aupadeshika="चक्षिँङ्"))
        self.assertEqual(SUTRAS["1.3.2"].propose(state), ())

    def test_corrected_catalogue_entries_derive_their_listed_roots(self) -> None:
        cases = {
            "01.0167": ("कक्खँ", "कक्ख्"),
            "01.0208": ("पेबृँ", "पेब्"),
            "10.0180": ("गुर्दँ", "गूर्द्"),
            "10.0397": ("रन्हँ", "रंह्"),
            "10.0470": ("कर्णँ", "कर्ण्"),
        }
        for index, (taught, expected) in cases.items():
            with self.subTest(index=index):
                entry = next(r for r in load_dhatupatha() if r.base_index == index)
                self.assertEqual((entry.aupadeshika, entry.dhatu), (taught, expected))
                actual, _, stop = derive_dhatu(entry)
                self.assertEqual((actual, stop), (expected, StopReason.SETTLED))

    def test_irregular_source_forms_exclude_documented_non_root_material(self) -> None:
        cases = {
            "01.0925": ("छदिः", "छद्", "source.citation", 2),
            "01.1166": ("ऋति", "ऋत्", "source.citation", 1),
            "05.0038": ("ऋक्षि", "ऋक्ष्", "source.pronunciation", 1),
        }
        for index, (taught, expected, source_rule, targets) in cases.items():
            with self.subTest(index=index):
                entry = next(r for r in load_dhatupatha() if r.base_index == index)
                self.assertEqual(entry.aupadeshika, taught)
                actual, trace, stop = derive_dhatu(entry)
                self.assertEqual((actual, stop), (expected, StopReason.SETTLED))
                step = next(s for s in trace if s.sutra == source_rule)
                self.assertEqual(len(step.targets), targets)
                completion = next(s for s in trace if s.sutra == "1.3.9")
                self.assertEqual(completion.targets, ())
                self.assertFalse(
                    any(f.name == "उपदेश" for f in completion.after.designations)
                )

    def test_removes_prefix_and_final_it_from_kr(self) -> None:
        entry = next(root for root in load_dhatupatha() if root.base_index == "08.0010")
        actual, trace, _ = derive_dhatu(entry)

        self.assertNotIn("डु", actual)
        self.assertNotIn("ञ्", actual)
        self.assertEqual(
            [step.sutra for step in trace],
            ["1.3.1", "1.3.3", "1.3.5", "1.3.9"],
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

    def test_purvatra_asiddham_orders_the_tripadi(self) -> None:
        asiddha = PurvatraAsiddham.is_asiddha_for
        self.assertTrue(asiddha("8.3.24", "8.4.58"))
        self.assertFalse(asiddha("8.4.58", "8.3.24"))
        self.assertTrue(asiddha("7.1.58", "8.3.24"))
        self.assertFalse(asiddha("8.3.24", "7.1.58"))
        self.assertFalse(PurvatraAsiddham.in_tripadi("test.a"))

    def test_tripadi_candidates_are_recorded_as_deferred(self) -> None:
        entry = next(root for root in load_dhatupatha() if root.base_index == "01.0510")
        result = derive(DerivationState.from_forms(entry))
        first = next(
            r for r in result.rounds if any(s.sutra == "8.3.24" for s in r.deferred)
        )
        self.assertEqual([s.sutra for s in first.deferred], ["8.3.24", "1.3.9"])
        self.assertNotIn("8.3.24", [s.sutra for s in first.candidates])
        self.assertNotIn("1.3.9", [s.sutra for s in first.candidates])

    def test_upadhayam_cha_lengthens_ik_before_upadha_r_or_va(self) -> None:
        cases = {"01.0020": "ऊर्द्", "01.0021": "कूर्द्", "01.0657": "पूर्व्"}
        for index, expected in cases.items():
            with self.subTest(index=index):
                entry = next(r for r in load_dhatupatha() if r.base_index == index)
                actual, trace, _ = derive_dhatu(entry)
                self.assertEqual(actual, expected)
                self.assertIn("8.2.78", [step.sutra for step in trace])

    def test_upadha_is_the_varna_before_the_last(self) -> None:
        state = DerivationState.from_forms("कुर्द्")
        group = state.groups[0]
        upadha = AloNtyatPurvaUpadha.of(state, group)
        self.assertEqual(upadha.sound if upadha else None, "र्")
        self.assertIsNone(
            AloNtyatPurvaUpadha.of(DerivationState.from_forms("ह्"), group)
        )

    def test_upadha_follows_elision_and_augments(self) -> None:
        entry = next(r for r in load_dhatupatha() if r.base_index == "01.0011")
        state = DerivationState.from_forms(entry)
        before = AloNtyatPurvaUpadha.of(state, state.groups[0])
        _, trace, _ = derive_dhatu(entry)
        after = AloNtyatPurvaUpadha.of(trace[-1].after, trace[-1].after.groups[0])
        # वदिँ has द् before its इत् इ; after elision and नुँम्, the उपधा is न्.
        self.assertEqual(before.sound if before else None, "द्")
        self.assertEqual(after.sound if after else None, "न्")

    def test_hrasva_dirgha_and_pluta_by_length(self) -> None:
        classify = UkaloJjhrasvaDirghaplutah.classify
        self.assertEqual(
            [classify(sound) for sound in ("उ", "ऊ", "ऊ३", "ए", "क्")],
            ["ह्रस्व", "दीर्घ", "प्लुत", "दीर्घ", None],
        )
        self.assertEqual(UkaloJjhrasvaDirghaplutah.dirgha_of("उ"), "ऊ")
        self.assertIsNone(UkaloJjhrasvaDirghaplutah.dirgha_of("ऊ"))

    def test_upadhayam_cha_records_its_definitions(self) -> None:
        entry = next(r for r in load_dhatupatha() if r.base_index == "01.0021")
        _, trace, _ = derive_dhatu(entry)
        step = next(s for s in trace if s.sutra == "8.2.78")
        self.assertEqual(step.supporting_sutras, ("1.1.65", "1.2.27"))

    def test_chhe_adds_tuk_after_a_hrasva_before_chha(self) -> None:
        cases = {"01.0242": "युच्छ्", "01.0234": "लच्छ्", "01.0244": "उच्छ्"}
        for index, expected in cases.items():
            with self.subTest(index=index):
                entry = next(r for r in load_dhatupatha() if r.base_index == index)
                actual, trace, _ = derive_dhatu(entry)
                self.assertEqual(actual, expected)
                self.assertEqual(
                    [s.sutra for s in trace if s.sutra in {"6.1.73", "8.4.40"}],
                    ["6.1.73", "8.4.40"],
                )
                tuk = next(s for s in trace if s.sutra == "6.1.73")
                self.assertEqual(tuk.supporting_sutras, ("1.1.46",))

    def test_jhalam_jash_voices_a_jhal_before_a_jhash(self) -> None:
        cases = {"01.0229": "सज्ज्", "06.0004": "भ्रज्ज्", "06.0011": "लज्ज्"}
        for index, expected in cases.items():
            with self.subTest(index=index):
                entry = next(r for r in load_dhatupatha() if r.base_index == index)
                actual, trace, _ = derive_dhatu(entry)
                self.assertEqual(actual, expected)
                self.assertEqual(
                    [s.sutra for s in trace if s.sutra in {"8.4.40", "8.4.53"}],
                    ["8.4.40", "8.4.53"],
                )

    def test_num_prevails_over_tuk_after_the_same_vowel(self) -> None:
        entry = next(r for r in load_dhatupatha() if r.base_index == "01.0243")
        actual, trace, stop = derive_dhatu(entry)
        self.assertEqual((actual, stop), (entry.dhatu, StopReason.SETTLED))
        self.assertNotIn("6.1.73", [step.sutra for step in trace])
        parasavarna = next(s for s in trace if s.sutra == "8.4.58")
        details = {
            detail.sutra: detail.reason for detail in parasavarna.rule_explanations
        }
        self.assertEqual(set(details), {"1.1.71", "1.1.9", "1.1.50"})
        self.assertIn("छ् and ञ् share a varga", details["1.1.9"])
        self.assertIn("ञ् is the nasal", details["1.1.50"])

    def test_chhe_ignores_a_long_vowel_before_chha(self) -> None:
        entry = next(r for r in load_dhatupatha() if r.base_index == "01.0238")
        _, trace, _ = derive_dhatu(entry)
        self.assertNotIn("6.1.73", [step.sutra for step in trace])

    def test_dirghat_adds_tuk_before_chha(self) -> None:
        for index in ("01.0233", "01.0238", "10.0170"):
            with self.subTest(index=index):
                entry = next(r for r in load_dhatupatha() if r.base_index == index)
                actual, trace, stop = derive_dhatu(entry)
                self.assertEqual((actual, stop), (entry.dhatu, StopReason.SETTLED))
                step = next(s for s in trace if s.sutra == "6.1.75")
                self.assertEqual(step.supporting_sutras, ("1.1.46",))
                self.assertNotIn("6.1.73", [s.sutra for s in trace])

    def test_dirghat_requires_a_long_vowel_followed_by_chha(self) -> None:
        rule = SUTRAS["6.1.75"]
        for form in ("अछ्", "आक्", "आ३छ्"):
            with self.subTest(form=form):
                self.assertEqual(rule.apply(DerivationState.from_forms(form)), ())

    def test_num_prevails_over_dirghat_after_the_same_vowel(self) -> None:
        entry = next(r for r in load_dhatupatha() if r.base_index == "01.0243")
        entry = replace(entry, aupadeshika="आछिँ")
        actual, trace, stop = derive_dhatu(entry)
        self.assertEqual((actual, stop), ("आञ्छ्", StopReason.SETTLED))
        self.assertIn("7.1.58", [step.sutra for step in trace])
        self.assertNotIn("6.1.75", [step.sutra for step in trace])

    def test_upadhayam_cha_needs_the_ik_before_an_upadha_r(self) -> None:
        for index in ("06.0121", "01.0572", "01.0002"):
            with self.subTest(index=index):
                entry = next(r for r in load_dhatupatha() if r.base_index == index)
                _, trace, _ = derive_dhatu(entry)
                self.assertNotIn("8.2.78", [step.sutra for step in trace])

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

    def test_initial_sh_conditioned_natva_reverts(self) -> None:
        for index in ("01.0535", "08.0002"):
            with self.subTest(index=index):
                entry = next(r for r in load_dhatupatha() if r.base_index == index)
                actual, trace, stop = derive_dhatu(entry)
                self.assertEqual((actual, stop), ("सन्", StopReason.SETTLED))
                step = next(s for s in trace if s.sutra == "6.1.64")
                self.assertIn("ण्", step.reason)
                self.assertEqual(
                    [detail.sutra for detail in step.rule_explanations],
                    ["8.4.1", "8.4.2"],
                )

    def test_initial_sh_natva_reversion_respects_interveners_and_root(self) -> None:
        rule = SUTRAS["6.1.64"]
        for form, expected in (
            ("षकण्", "सकन्"),
            ("षयण्", "सयन्"),
            ("षतण्", "सतण्"),
            ("षरण्", "सरण्"),
            ("षषण्", "सषण्"),
        ):
            with self.subTest(form=form):
                state = DerivationState.from_forms(form)
                state = replace(
                    state,
                    designations=(Designation(state.groups[0].ref, "धातु", "1.3.1"),),
                )
                step = rule.apply(state)[0]
                self.assertEqual(render_varnas(step.after.visible_varnas()), expected)

        state = DerivationState.from_forms("ष", "ण्")
        state = replace(
            state,
            designations=(Designation(state.groups[0].ref, "धातु", "1.3.1"),),
        )
        self.assertEqual(
            render_varnas(rule.apply(state)[0].after.visible_varnas()), "सण्"
        )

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
