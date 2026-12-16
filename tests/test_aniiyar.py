"""अनीयर् selection, stem derivation and audit."""

from unittest import TestCase

from audit_registry import run_audit
from derivation_options import krtya_rules, verbal_derivation_state
from dhatupatha import find_dhatus, load_dhatupatha
from pratyaya import Pratyaya
from render import render_varnas
from resolver import StopReason, derive
from sutras.adhyaya_01.pada_02.sutra_001 import affix_it_sounds


class AniiyarTest(TestCase):
    def test_kr_marks_and_elides_final_r_before_natva(self) -> None:
        initial = verbal_derivation_state(find_dhatus("08.0010")[0])
        result = derive(initial, krtya_rules("अनीयर्"))
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "करणीय")
        affix = next(group for group in result.state.groups if group.pratyaya)
        self.assertEqual(affix.original_form, "अनीयर्")
        self.assertEqual(affix_it_sounds(result.state, affix), {"र्"})
        self.assertTrue(
            {"कृत्य", "आर्धधातुक"}
            <= {fact.name for fact in result.state.designations_for(affix.ref)}
        )
        marker = affix.members[-1]
        self.assertTrue(
            any(
                step.sutra == "1.3.9" and marker in step.targets
                for step in result.steps
            )
        )
        self.assertEqual(derive(result.state, krtya_rules("अनीयर्")).steps, ())

    def test_audit_checks_vowel_sandhi_with_independent_stems(self) -> None:
        entries = [find_dhatus(index)[0] for index in ("03.0010", "05.0005")]
        da, chi = run_audit("aniiyar", entries).rows
        self.assertEqual(
            (da.status, da.actual, da.expected), ("Matching", "दानीय", ("दानीय",))
        )
        self.assertIn("6.1.101", da.rules)
        self.assertEqual(
            (chi.status, chi.actual, chi.expected), ("Matching", "चयनीय", ("चयनीय",))
        )
        self.assertIn("6.1.78", chi.rules)

    def test_shvakka_uses_the_documented_satva_and_natva_reference(self) -> None:
        (row,) = run_audit("aniiyar", find_dhatus("01.0114")).rows
        self.assertEqual(
            (row.status, row.actual, row.expected),
            ("Matching", "ष्वक्कणीय", ("ष्वक्कणीय",)),
        )
        self.assertIn("8.4.2", row.rules)
        self.assertIn("सत्व-प्रतिषेध", row.reference_note)

    def test_chakshing_uses_the_sourced_khya_stem(self) -> None:
        (row,) = run_audit("aniiyar", find_dhatus("02.0007")).rows
        self.assertEqual(
            (row.status, row.actual, row.expected), ("Matching", "ख्यानीय", ("ख्यानीय",))
        )
        self.assertIn("2.4.54", row.rules)
        self.assertIn("Sahajabodha", row.reference_note)

    def test_vowel_merge_respects_lopa_and_does_not_create_an_it_context(self) -> None:
        entries = [find_dhatus(index)[0] for index in ("01.1125", "01.0923")]
        gup, jna = run_audit("aniiyar", entries).rows
        self.assertEqual((gup.status, gup.actual), ("Matching", "जुगुप्सनीय"))
        self.assertIn("6.4.48", gup.rules)
        self.assertNotIn("6.1.101", gup.rules)
        self.assertEqual((jna.status, jna.actual), ("Matching", "ज्ञानीय"))
        self.assertIn("6.1.101", jna.rules)
        self.assertNotIn("7.2.35", jna.rules)

    def test_ner_aniti_blocks_grade_at_the_churadi_junction(self) -> None:
        entry = find_dhatus("10.0001")[0]
        initial = verbal_derivation_state(entry)
        result = derive(initial, krtya_rules("अनीयर्"))
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "चोरणीय")
        lopa = next(step for step in result.steps if step.sutra == "6.4.51")
        nic = next(
            group for group in result.state.groups if group.original_form == "णिच्"
        )
        self.assertEqual(result.state.visible_varnas(nic), ())
        self.assertIn("7.3.84", {block.sutra for block in lopa.blocked_applications})
        self.assertEqual(derive(result.state, krtya_rules("अनीयर्")).steps, ())

        for audit, expected in (("tumun", "चोरयितुम्"), ("tavya", "चोरयितव्य")):
            with self.subTest(audit=audit):
                (row,) = run_audit(audit, (entry,)).rows
                self.assertEqual((row.status, row.actual), ("Matching", expected))
                self.assertIn("7.2.35", row.rules)
                self.assertNotIn("6.4.51", row.rules)

    def test_ner_aniti_does_not_expose_a_new_upadha_for_grade(self) -> None:
        entries = [find_dhatus(index)[0] for index in ("10.0408", "10.0023")]
        krp, urj = run_audit("aniiyar", entries).rows
        self.assertEqual((krp.status, krp.actual), ("Matching", "कृपणीय"))
        self.assertIn("6.4.51", krp.rules)
        self.assertNotIn("7.3.86", krp.rules)
        self.assertEqual((urj.status, urj.actual), ("Matching", "ऊर्जनीय"))
        self.assertEqual(urj.rules.count("8.2.78"), 1)

    def test_ner_aniti_applies_to_attached_ning(self) -> None:
        initial = verbal_derivation_state(find_dhatus("01.0511")[0])
        initial = initial.attach_pratyaya(
            initial.groups[0],
            Pratyaya("णिङ्", "3.1.30", vibhakti=False, taddhita=False, dhatoh=True),
        )
        result = derive(initial, krtya_rules("अनीयर्"))
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "कामनीय")
        self.assertIn("6.4.51", [step.sutra for step in result.steps])

    def test_app_offers_aniiyar_under_krtya(self) -> None:
        from streamlit.testing.v1 import AppTest

        app = AppTest.from_file("../app.py").run(timeout=60)
        index = next(
            i
            for i, entry in enumerate(load_dhatupatha())
            if entry.base_index == "08.0010"
        )
        app.selectbox(key="dhatu_choice").select_index(index).run()
        app.selectbox(key="pratyaya_choice").select("अनीयर्").run()
        self.assertEqual(app.selectbox(key="artha_choice").value, "कृत्याः")
        app.selectbox(key="artha_detail").select("कर्मणि").run()
        app.button(key="run_derivation").click().run()
        self.assertFalse(app.exception)
        self.assertIn("करणीय", [item.value for item in app.markdown])
