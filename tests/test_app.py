"""Exercise the Streamlit derivation workflow."""

from unittest import TestCase
from unittest.mock import patch

import pandas as pd
from streamlit.testing.v1 import AppTest
from streamlit.testing.v1.element_tree import Element

from app import render_varnas, target_text, visible_text
from dhatupatha import load_dhatupatha
from resolver import Conflict, DerivationResult, ResolutionRound, StopReason
from step import DerivationState, Step
from sutra import SupportingSutra


def resolution_panels(app: AppTest) -> list[str]:
    return [
        item.value
        for item in app.get("html")
        if isinstance(item, Element) and 'class="sv-resolution"' in item.value
    ]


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
        app.selectbox[0].select_index(1).run()
        app.button[0].click().run()

        self.assertFalse(app.exception)
        self.assertIn("Settled", app.success[0].value)
        self.assertIn("एध्", [item.value for item in app.markdown])
        panels = resolution_panels(app)
        self.assertEqual(len(panels), 2)
        self.assertIn('sv-resolution-status--either">Either order', panels[0])
        self.assertIn('sv-resolution-status--deferred">Deferred', panels[0])
        self.assertIn('sv-resolution-reason">Same result in either order.', panels[0])
        self.assertIn("Collect all इत् markers before लोप", panels[0])
        self.assertFalse(
            any(item.label.startswith("Rule resolution") for item in app.expander)
        )
        text = [item.value for item in app.markdown]
        self.assertTrue(any("1.1.8 · मुखनासिकावचनोऽनुनासिकः" in line for line in text))
        self.assertTrue(any("1.1.60 · अदर्शनं लोपः" in line for line in text))
        self.assertIn("**[1. 1.3.1 · भूवादयो धातवः](?sutra=1.3.1)**", text)
        self.assertIn("**[2. 1.3.2 · उपदेशेऽजनुनासिक इत्](?sutra=1.3.2)**", text)
        self.assertIn("**[3. 1.3.9 · तस्य लोपः](?sutra=1.3.9)**", text)
        self.assertTrue(any("nasalized vowel" in item for item in text))
        cards = "".join(
            element.value for element in app.get("html") if isinstance(element, Element)
        )
        self.assertEqual(cards.count('class="sv-card"'), 4)
        self.assertNotIn("Before", [item.value for item in app.caption])
        self.assertNotIn("After", [item.value for item in app.caption])
        self.assertIn('धातु<span class="sv-new">new</span>', cards)
        self.assertIn('<del lang="sa">अँ</del>', cards)
        self.assertIn("Target: अँ", [item.value for item in app.caption])
        self.assertIn("Supporting rules: 1.3.2", [item.value for item in app.caption])

    def test_audit_is_a_separate_page(self) -> None:
        app = AppTest.from_file("../app.py").run(timeout=60)
        self.assertFalse(app.exception)
        self.assertEqual([tab.label for tab in app.tabs], ["Derive", "Sutras"])
        self.assertFalse(app.metric)
        app.switch_page("app_pages/audit.py").run()
        self.assertFalse(app.exception)
        self.assertFalse(app.tabs)
        self.assertEqual(
            app.selectbox[0].options,
            [
                "Dhātu preparation",
                "तुमुन् forms",
                "तव्य stems",
                "तव्यत् stems",
                "अनीयर् stems",
                "यत् stems",
            ],
        )
        self.assertFalse(app.metric)

    def test_requires_a_selection(self) -> None:
        app = AppTest.from_file("../app.py").run()
        self.assertTrue(app.selectbox(key="pratyaya_choice").proto.disabled)
        self.assertTrue(app.selectbox(key="artha_choice").proto.disabled)
        self.assertTrue(app.button(key="run_derivation").proto.disabled)

    def test_dhatu_filters_combine_and_clear_without_losing_the_result(self) -> None:
        app = AppTest.from_file("../app.py").run()
        roots = load_dhatupatha()
        app.multiselect(key="dhatu_filter_gana").set_value(["तनादि", "चुरादि"])
        app.multiselect(key="dhatu_filter_pada").select("उभयपदम्").run()
        picker = app.selectbox(key="dhatu_choice")
        expected = [r.base_index for r in roots if r.gana in {8, 10} and r.pada == "U"]
        self.assertEqual(
            [option.split(" · ")[0] for option in picker.options], expected
        )
        picker.select_index(expected.index("08.0010")).run()
        app.selectbox(key="pratyaya_choice").select("तुमुन्")
        app.button(key="run_derivation").click().run()
        self.assertFalse(app.exception)
        self.assertIn("कर्तुम्", [item.value for item in app.markdown])

        app.multiselect(key="dhatu_filter_gana").set_value(["तनादि"]).run()
        self.assertEqual(app.selectbox(key="dhatu_choice").value.base_index, "08.0010")

        app.multiselect(key="dhatu_filter_antargana").select("कुटादिः").run()
        self.assertEqual(app.selectbox(key="dhatu_choice").options, [])
        self.assertTrue(app.button(key="run_derivation").proto.disabled)
        self.assertIn(
            "No entries match these filters.", [item.value for item in app.info]
        )
        self.assertIn("कर्तुम्", [item.value for item in app.markdown])

        app.button(key="clear_dhatu_filters").click().run()
        self.assertEqual(len(app.selectbox(key="dhatu_choice").options), len(roots))
        self.assertEqual(app.multiselect(key="dhatu_filter_gana").value, [])

    def test_advanced_dhatu_filters_can_exclude_a_sound_class(self) -> None:
        app = AppTest.from_file("../app.py").run()
        app.multiselect(key="dhatu_filter_anubandha").select("ड्वित्").run()
        picker = app.selectbox(key="dhatu_choice")
        self.assertTrue(
            any(option.startswith("01.1151 · ") for option in picker.options)
        )
        self.assertTrue(
            any(option.startswith("03.0006 · ") for option in picker.options)
        )

        app.multiselect(key="dhatu_filter_final").select("अजन्तः")
        app.multiselect(key="dhatu_filter_exclude").select("final").run()
        self.assertFalse(app.exception)
        options = app.selectbox(key="dhatu_choice").options
        self.assertTrue(any(option.startswith("01.1151 · ") for option in options))
        self.assertFalse(any(option.startswith("03.0006 · ") for option in options))

    def test_new_selection_replaces_result_and_shows_blocks(self) -> None:
        app = AppTest.from_file("../app.py").run()
        app.selectbox[0].select_index(1).run()
        app.button[0].click().run()

        index = next(
            i
            for i, root in enumerate(load_dhatupatha())
            if root.base_index == "01.1143"
        )
        app.selectbox[0].select_index(index).run()
        app.button[0].click().run()

        self.assertFalse(app.exception)
        self.assertIn("01.1143", app.caption[1].value)
        self.assertTrue(
            any(
                'sv-resolution-status--blocked">Blocked' in panel
                for panel in resolution_panels(app)
            )
        )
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
        app.selectbox[0].select_index(index).run()
        app.button[0].click().run()

        self.assertFalse(app.exception)
        panels = resolution_panels(app)
        panel = next(
            panel
            for panel in panels
            if 'Blocked by <strong><a href="?sutra=7.1.58"' in panel
        )
        self.assertIn('sv-resolution-status--applied">Applied', panel)
        self.assertIn('sv-resolution-status--blocked">Blocked', panel)
        self.assertIn(
            '<strong><a href="?sutra=6.1.73">6.1.73 · छे च</a></strong>', panel
        )
        self.assertIn("1.4.2 · विप्रतिषेधे परं कार्यम्", panel)
        self.assertIn("नुम् and तुक् both seek the position after उ", panel)
        self.assertIn("Lecture 12, slide 13 · विप्रतिषेध", panel)
        self.assertTrue(any("8.2.1 · पूर्वत्रासिद्धम्" in panel for panel in panels))
        self.assertTrue(
            any(
                "सपादसप्ताध्यायी complete → त्रिपादी begins" in line.value
                for line in app.markdown
            )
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
            app.selectbox[0].select_index(0).run()
            app.button[0].click().run()

        self.assertFalse(app.exception)
        self.assertIn("Unresolved", app.warning[0].value)
        (panel,) = resolution_panels(app)
        self.assertIn("Precedence is unknown", panel)
        self.assertIn("Unresolved · no rule applied", panel)
        self.assertIn("<strong>test.1</strong>", panel)

    def test_kut_guna_explains_it_deferral_and_the_existing_prohibition(self) -> None:
        app = AppTest.from_file("../app.py").run()
        index = next(
            i
            for i, root in enumerate(load_dhatupatha())
            if root.base_index == "06.0093"
        )
        app.selectbox[0].select_index(index).run()
        app.selectbox(key="pratyaya_choice").select("तुमुन्")
        app.button[0].click().run()
        self.assertFalse(app.exception)
        panels = resolution_panels(app)
        panel = next(panel for panel in panels if "कुट्तुम् → कुटितुम्" in panel)
        self.assertIn(
            '<strong><a href="?sutra=7.3.86">7.3.86 · पुगन्तलघूपधस्य च</a></strong>', panel
        )
        self.assertIn('sv-resolution-intent">उ ↛ ओ', panel)
        self.assertIn("(+इट्) → recheck", panel)
        self.assertIn(
            'sv-resolution-reason">⊣ Blocked by <strong><a href="?sutra=1.1.5">1.1.5 · क्ङिति च</a>',
            panel,
        )
        self.assertIn(
            'तुमुन् → ङित् (<strong><a href="?sutra=1.2.1">1.2.1 · गाङ्कुटादिभ्योऽञ्णिन्ङित्</a>',
            panel,
        )
        self.assertIn("<details><summary>Explanations</summary>", panel)
        self.assertIn("तुमुन् is treated as ङित् under 1.2.1", panel)
        self.assertIn("Lecture 16, slide 7 · When इट् is added", panel)
        self.assertIn("Lecture 33, slide 10 · कुटादि अतिदेश with तव्य", panel)
        self.assertTrue(
            any('sv-resolution-status--blocked">Blocked' in panel for panel in panels)
        )
        self.assertIn("कुटितुम्", [line.value for line in app.markdown])


class SutraPageTestCase(TestCase):
    def test_full_catalogue_and_explanation_links(self) -> None:
        app = AppTest.from_file("../app.py").run(timeout=60)
        self.assertFalse(app.exception)
        table = app.dataframe[-1].value
        self.assertEqual(len(table), 3983)
        self.assertEqual(table.iloc[0]["Number"], "1.1.1")
        self.assertEqual(table.iloc[-1]["Number"], "8.4.68")
        self.assertEqual(
            table.set_index("Number").loc["1.3.2", "Explanation"], "?sutra=1.3.2"
        )
        for number in ("1.1.1", "1.1.2", "1.1.3"):
            self.assertEqual(
                table.set_index("Number").loc[number, "Explanation"], f"?sutra={number}"
            )
        self.assertTrue(pd.isna(table.set_index("Number").loc["1.1.4", "Explanation"]))

    def test_search_filters_and_empty_state(self) -> None:
        app = AppTest.from_file("../app.py").run(timeout=60)
        app.text_input[0].set_value("१.३.२").run()
        self.assertEqual(app.dataframe[-1].value.iloc[0]["Number"], "1.3.2")
        app.text_input[0].set_value("उपदेशेऽजनुनासिक").run()
        self.assertEqual(len(app.dataframe[-1].value), 1)
        next(box for box in app.selectbox if box.label == "Adhyāya").select(8).run()
        self.assertTrue(any("No sutras match" in item.value for item in app.info))
        next(box for box in app.selectbox if box.label == "Adhyāya").select(None)
        app.text_input[0].set_value("")
        app.checkbox[0].check().run()
        from sutras import SUTRAS

        self.assertEqual(len(app.dataframe[-1].value), len(SUTRAS))

    def test_deep_link_shows_existing_notes_and_handles_unknown_id(self) -> None:
        app = AppTest.from_file("../app.py")
        app.query_params["sutra"] = "1.1.8"
        app.run(timeout=60)
        self.assertFalse(app.exception)
        from sutras import SUTRAS

        rule = SUTRAS["1.1.8"]
        assert isinstance(rule, SupportingSutra)
        self.assertIn(rule.description, [m.value for m in app.markdown])
        self.assertIn("1.1.8 · मुखनासिकावचनोऽनुनासिकः", [m.value for m in app.subheader])
        app.query_params["sutra"] = "unknown"
        app.run()
        self.assertFalse(app.exception)
        self.assertTrue(
            any("No explanation has been added" in i.value for i in app.info)
        )
