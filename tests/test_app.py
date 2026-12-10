"""Exercise the Streamlit derivation workflow."""

from unittest import TestCase
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from app import render_varnas, target_text, visible_text
from dhatupatha import load_dhatupatha
from resolver import Conflict, DerivationResult, ResolutionRound, StopReason
from step import DerivationState, Step


class AppTestCase(TestCase):
    def test_combine_varnas_with_annotations(self) -> None:
        for form in ("च॒क्षिँ॒ङ्", "अँ३॑", "कुँअ", "डुपचँष्"):
            with self.subTest(form=form):
                state = DerivationState.from_forms(form)
                self.assertEqual(visible_text(state), form)
        state = DerivationState.from_forms("डुपचँष्")
        self.assertEqual(target_text(state, state.groups[0].members[:2]), "डु")
        self.assertEqual(render_varnas(()), "")

    def test_select_and_derive_root(self) -> None:
        app = AppTest.from_file("../app.py").run()
        self.assertFalse(app.exception)
        app.selectbox[0].select_index(1)
        app.button[0].click().run()

        self.assertFalse(app.exception)
        self.assertIn("Settled", app.success[0].value)
        self.assertIn("एध्", [item.value for item in app.markdown])
        self.assertEqual(
            [item.label for item in app.expander],
            ["Rule details", "Rule details", "About the source"],
        )
        text = [item.value for item in app.markdown]
        self.assertTrue(any("1.1.8 · मुखनासिकावचनोऽनुनासिकः" in line for line in text))
        self.assertTrue(any("1.1.60 · अदर्शनं लोपः" in line for line in text))
        self.assertIn("**1. 1.3.1 · भूवादयो धातवः**", text)
        self.assertIn("**2. 1.3.2 · उपदेशेऽजनुनासिक इत्**", text)
        self.assertIn("**3. 1.3.9 · तस्य लोपः**", text)
        self.assertTrue(any("nasalized vowel" in item for item in text))
        self.assertEqual(text.count("एधँ"), 5)
        self.assertEqual(text.count("एध्"), 2)
        self.assertIn("Target: अँ", [item.value for item in app.caption])
        self.assertIn("Supporting rules: 1.3.2", [item.value for item in app.caption])

    def test_audit_tab_reports_mismatches(self) -> None:
        app = AppTest.from_file("../app.py").run(timeout=60)

        self.assertFalse(app.exception)
        self.assertEqual([tab.label for tab in app.tabs], ["Derive", "Audit"])
        metrics = {item.label: item.value for item in app.metric}
        self.assertEqual(metrics["Gaṇasūtras excluded"], "30")
        self.assertEqual(
            int(metrics["Matching"]) + int(metrics["Mismatching"]),
            int(metrics["Checked"]),
        )
        mismatching = int(metrics["Mismatching"])
        if mismatching:
            self.assertEqual(len(app.dataframe[0].value), mismatching)
        else:
            self.assertTrue(
                any(
                    "No mismatches under the installed rules" in i.value
                    for i in app.info
                )
            )
            self.assertEqual(len(app.dataframe), 0)

    def test_requires_a_selection(self) -> None:
        app = AppTest.from_file("../app.py").run()
        app.button[0].click().run()

        self.assertFalse(app.exception)
        self.assertIn("Choose a dhātu", app.warning[0].value)

    def test_new_selection_replaces_result_and_shows_blocks(self) -> None:
        app = AppTest.from_file("../app.py").run()
        app.selectbox[0].select_index(1)
        app.button[0].click().run()

        index = next(
            i
            for i, root in enumerate(load_dhatupatha())
            if root.base_index == "01.1143"
        )
        app.selectbox[0].select_index(index)
        app.button[0].click().run()

        self.assertFalse(app.exception)
        self.assertIn("01.1143", app.caption[1].value)
        self.assertIn("Blocked applications", [item.value for item in app.subheader])
        self.assertTrue(any("blocked" in item.value for item in app.markdown))
        self.assertIn(
            "**2. varttika.ir-it · इँर इत्संज्ञा वाच्या**",
            [item.value for item in app.markdown],
        )

    def test_num_tuk_conflict_shows_its_precedence_detail(self) -> None:
        app = AppTest.from_file("../app.py").run()
        index = next(
            i
            for i, root in enumerate(load_dhatupatha())
            if root.base_index == "01.0243"
        )
        app.selectbox[0].select_index(index)
        app.button[0].click().run()

        self.assertFalse(app.exception)
        text = [item.value for item in app.markdown]
        self.assertIn("7.1.58 blocked 6.1.73 on उ.", text)
        self.assertIn("Precedence details", [item.label for item in app.expander])
        self.assertTrue(any("1.4.2 · विप्रतिषेधे परं कार्यम्" in line for line in text))
        self.assertTrue(
            any("नुम् and तुक् both seek the position after उ" in line for line in text)
        )

    def test_unresolved_conflict_is_exposed(self) -> None:
        root = load_dhatupatha()[0]
        state = DerivationState.from_forms(root)
        target = (state.groups[0].ref,)
        first = Step("test.1", state, state, target, "First proposal")
        second = Step("test.2", state, state, target, "Second proposal")
        conflict = Conflict((first, second), "Precedence is unknown.")
        result = DerivationResult(
            state,
            (ResolutionRound(state, (first, second), (), conflicts=(conflict,)),),
            StopReason.UNRESOLVED,
        )
        with patch("resolver.derive", return_value=result):
            app = AppTest.from_file("../app.py").run()
            app.selectbox[0].select_index(0)
            app.button[0].click().run()

        self.assertFalse(app.exception)
        self.assertIn("Unresolved", app.warning[0].value)
        self.assertTrue(
            any("Precedence is unknown" in item.value for item in app.markdown)
        )
        self.assertTrue(any("test.1" in item.value for item in app.markdown))
