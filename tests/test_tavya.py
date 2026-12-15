"""तव्य selection, कृत्य designation and stem audits."""

from unittest import TestCase
from unittest.mock import patch

from audit_registry import run_audit
from derivation_options import tavya_rules, verbal_derivation_state
from dhatupatha import find_dhatus, load_dhatupatha
from render import render_varnas
from resolver import StopReason, derive
from scripts.import_tumun_reference import extract


class TavyaTest(TestCase):
    def test_tavya_is_explicit_and_forms_a_krtya_stem(self) -> None:
        initial = verbal_derivation_state(find_dhatus("08.0010")[0])
        self.assertNotIn("3.1.96", [step.sutra for step in derive(initial).steps])
        result = derive(initial, tavya_rules())
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "कर्तव्य")
        affix = next(group for group in result.state.groups if group.pratyaya)
        self.assertEqual(affix.original_form, "तव्य")
        names = {fact.name for fact in result.state.designations_for(affix.ref)}
        self.assertTrue({"प्रत्यय", "कृत्", "कृत्य", "आर्धधातुक"} <= names)
        self.assertTrue(any(f.name == "प्रातिपदिक" for f in result.state.designations))
        self.assertFalse(any(f.name == "अव्यय" for f in result.state.designations))
        self.assertEqual(derive(result.state, tavya_rules()).steps, ())

    def test_reference_audit_includes_it_and_prefixed_sanadyanta_forms(self) -> None:
        entries = [find_dhatus(index)[0] for index in ("01.0001", "10.0368")]
        result = run_audit("tavya", entries)
        bhu, sad = result.rows
        self.assertEqual((bhu.status, bhu.actual), ("Matching", "भवितव्य"))
        self.assertIn("7.2.35", bhu.rules)
        self.assertEqual((sad.status, sad.actual), ("Matching", "आसादयितव्य"))
        self.assertLess(sad.rules.index("3.1.32"), sad.rules.index("3.1.96"))
        self.assertEqual(sad.expected, ("आसत्तव्य", "आसादयितव्य"))

    def test_tavyat_audit_checks_the_marker_as_well_as_the_spelling(self) -> None:
        entry = find_dhatus("01.0001")[0]
        (row,) = run_audit("tavyat", [entry]).rows
        self.assertEqual((row.status, row.actual), ("Matching", "भवितव्य"))
        self.assertIn("1.3.3", row.rules)

        with patch("audit_registry.tavya_rules", return_value=tavya_rules()):
            (incorrect_affix,) = run_audit("tavyat", [entry]).rows
        self.assertEqual(incorrect_affix.status, "Error")
        self.assertIn("3.1.96 did not introduce तव्यत्", incorrect_affix.error)

    def test_importer_compares_only_stems_and_accepts_alternatives(self) -> None:
        source = {
            "a": {"तव्य": "कर्तव्य,कर्तव्यः,कर्तव्या,कर्तव्यम्;कार्य/कर्तव्य,,, "},
            "b": {"तुमुन्": "कर्तुम्,,,"},
        }
        self.assertEqual(extract(source, "तव्य"), {"a": ["कर्तव्य", "कार्य"]})

    def test_app_derives_tavya_in_bhava_or_karma(self) -> None:
        from streamlit.testing.v1 import AppTest

        app = AppTest.from_file("../app.py").run(timeout=60)
        index = next(
            i
            for i, entry in enumerate(load_dhatupatha())
            if entry.base_index == "08.0010"
        )
        app.selectbox(key="dhatu_choice").select_index(index).run()
        app.selectbox(key="pratyaya_choice").select("तव्य").run()
        self.assertEqual(app.selectbox(key="artha_choice").value, "कृत्याः")
        self.assertTrue(app.button(key="run_derivation").proto.disabled)
        app.selectbox(key="artha_detail").select("कर्मणि").run()
        app.button(key="run_derivation").click().run()
        self.assertFalse(app.exception)
        self.assertIn("कर्तव्य", [item.value for item in app.markdown])

        app.selectbox(key="pratyaya_choice").select("तव्यत्")
        app.button(key="run_derivation").click().run()
        self.assertFalse(app.exception)
        self.assertIn("कर्तव्य", [item.value for item in app.markdown])
        self.assertTrue(
            any("कृत्याः · तव्यत् · कर्मणि" in item.value for item in app.caption)
        )
