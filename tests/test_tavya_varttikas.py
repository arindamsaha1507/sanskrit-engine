"""The कर्तरि and केलिमर् vārttikas under 3.1.96."""

from unittest import TestCase

from derivation_options import (
    kartari_tavyat_rules,
    kelimar_rules,
    tavya_rules,
    verbal_derivation_state,
)
from dhatupatha import find_dhatus, load_dhatupatha
from render import render_varnas
from resolver import StopReason, derive
from sutras.adhyaya_01.pada_02.sutra_001 import affix_it_sounds


class TavyaVarttikasTest(TestCase):
    def test_vas_nivase_tavyat_is_nit_only_in_kartari(self) -> None:
        initial = verbal_derivation_state(find_dhatus("01.1160")[0])
        result = derive(initial, kartari_tavyat_rules())
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "वास्तव्य")
        affix = next(group for group in result.state.groups if group.pratyaya)
        self.assertEqual(affix.original_form, "तव्यत्")
        self.assertEqual(affix_it_sounds(result.state, affix), {"त्"})
        self.assertIn("णित्", {f.name for f in result.state.designations_for(affix.ref)})
        self.assertIn("7.2.116", [step.sutra for step in result.steps])

        regular = derive(initial, tavya_rules("तव्यत्"))
        self.assertEqual(render_varnas(regular.state.visible_varnas()), "वस्तव्य")
        homonym = verbal_derivation_state(find_dhatus("02.0013")[0])
        self.assertFalse(derive(homonym, kartari_tavyat_rules()).state.attachments)

    def test_kelimar_krt_stems_with_it_lopa_and_no_upadha_guna(self) -> None:
        for index, expected in (("01.1151", "पचेलिम"), ("07.0002", "भिदेलिम")):
            with self.subTest(index=index):
                initial = verbal_derivation_state(find_dhatus(index)[0])
                result = derive(initial, kelimar_rules())
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)
                affix = next(group for group in result.state.groups if group.pratyaya)
                self.assertEqual(affix_it_sounds(result.state, affix), {"क्", "र्"})
                names = {f.name for f in result.state.designations_for(affix.ref)}
                self.assertTrue({"कृत्", "कृत्य", "आर्धधातुक"} <= names)
                self.assertTrue(
                    any(f.name == "प्रातिपदिक" for f in result.state.designations)
                )
                self.assertFalse(derive(initial).state.attachments)

    def test_app_derives_both_varttikas(self) -> None:
        from streamlit.testing.v1 import AppTest

        app = AppTest.from_file("../app.py").run(timeout=60)
        for index, artha, affix, expected in (
            ("01.1160", "कर्तरि", "तव्यत्", "वास्तव्य"),
            ("07.0002", "कर्मकर्तरि", "केलिमर्", "भिदेलिम"),
        ):
            choice = next(
                i
                for i, entry in enumerate(load_dhatupatha())
                if entry.base_index == index
            )
            app.selectbox(key="dhatu_choice").select_index(choice).run()
            app.selectbox(key="pratyaya_choice").select(affix).run()
            app.selectbox(key="artha_detail").select(artha).run()
            app.button(key="run_derivation").click().run()
            self.assertFalse(app.exception)
            self.assertIn(expected, [item.value for item in app.markdown])

        dwelling = next(
            i
            for i, entry in enumerate(load_dhatupatha())
            if entry.base_index == "01.1160"
        )
        app.selectbox(key="dhatu_choice").select_index(dwelling).run()
        details = app.selectbox(key="artha_detail")
        self.assertEqual(details.value, "भावे")
        self.assertEqual(len(details.options), 1)
        self.assertFalse(app.exception)
