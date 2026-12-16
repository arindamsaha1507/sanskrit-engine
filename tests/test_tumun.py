"""Purpose-infinitive selection and the classification of its derived form."""

from dataclasses import replace
from unittest import TestCase

from dhatupatha import find_dhatus, load_dhatupatha
from pratyaya import Pratyaya
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState
from sutras import SOURCE_RULES, SUTRAS, VARTTIKAS
from sutras.adhyaya_03.pada_03.sutra_010 import TumunnvulauKriyayamKriyarthayam


def tumun_rules():
    return (
        *(r for key, r in SUTRAS.items() if key != "3.3.10"),
        *SOURCE_RULES.values(),
        *VARTTIKAS.values(),
        TumunnvulauKriyayamKriyarthayam(purpose_infinitive=True),
    )


class TumunTest(TestCase):
    def test_requires_explicit_purpose_choice_and_typed_dhatu(self) -> None:
        initial = DerivationState.from_forms(find_dhatus("08.0010")[0])
        self.assertNotIn("3.3.10", [s.sutra for s in derive(initial).steps])
        result = derive(DerivationState.from_forms("कृ"), tumun_rules())
        self.assertNotIn("3.3.10", [s.sutra for s in result.steps])

    def test_kr_tumun_retains_tum_and_reaches_kartum(self) -> None:
        result = derive(
            DerivationState.from_forms(find_dhatus("08.0010")[0]), tumun_rules()
        )
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        introduction = next(s for s in result.steps if s.sutra == "3.3.10")
        affix = next(
            g
            for g in introduction.after.groups
            if g.pratyaya and g.original_form == "तुमुन्"
        )
        self.assertEqual(render_varnas(result.state.visible_varnas(affix)), "तुम्")
        self.assertEqual(render_varnas(result.state.visible_varnas()), "कर्तुम्")
        krt = next(s for s in result.steps if s.sutra == "3.1.93")
        stem_step = next(s for s in result.steps if s.sutra == "1.2.46")
        self.assertLess(result.steps.index(krt), result.steps.index(stem_step))
        self.assertEqual(krt.targets, (affix.ref,))
        stem_fact = next(f for f in result.state.designations if f.sutra == "1.2.46")
        self.assertEqual(stem_fact.name, "प्रातिपदिक")
        stem = next(g for g in result.state.groups if g.ref == stem_fact.bearer)
        self.assertEqual(stem.components, stem_step.targets)
        self.assertEqual(render_varnas(result.state.visible_varnas(stem)), "कर्तुम्")
        avyaya = next(s for s in result.steps if s.sutra == "1.1.39")
        self.assertEqual(avyaya.targets, (stem.ref,))
        self.assertIn("म् in तुमुन्", avyaya.reason)
        self.assertIn("अव्यय", [f.name for f in result.state.designations_for(stem.ref)])
        self.assertNotIn(
            "अव्यय", [f.name for f in result.state.designations_for(affix.ref)]
        )
        self.assertIn(
            "आर्धधातुक", [f.name for f in result.state.designations_for(affix.ref)]
        )
        self.assertNotIn(
            "उपदेश", [f.name for f in result.state.designations_for(affix.ref)]
        )
        self.assertIn(
            "उच्चारणार्थ",
            [f.name for f in result.state.designations_for(affix.members[-2])],
        )
        self.assertNotIn(
            "इत्", [f.name for f in result.state.designations_for(affix.members[-2])]
        )
        self.assertIn(
            "इत्", [f.name for f in result.state.designations_for(affix.members[-1])]
        )
        self.assertEqual(derive(result.state, tumun_rules()).steps, ())

    def test_avyaya_reads_the_taught_ending_of_the_attached_krt(self) -> None:
        ids = ("1.3.3", "1.3.9", "3.1.1", "3.1.93", "1.2.46", "1.1.39")
        rules = tuple(SUTRAS[rule_id] for rule_id in ids)
        state = DerivationState.from_forms("दृश्")
        base = state.groups[0]
        ech = derive(state.attach_pratyaya(base, Pratyaya("असे", "3.4.9")), rules)
        self.assertIn("1.1.39", [step.sutra for step in ech.steps])

        ac = derive(state.attach_pratyaya(base, Pratyaya("अच्", "3.1.134")), rules)
        self.assertNotIn("1.1.39", [step.sutra for step in ac.steps])
        affix_ref = ac.state.attachments[0].affix
        affix = next(group for group in ac.state.groups if group.ref == affix_ref)
        final = ac.state.visible_varnas(affix)[-1]
        changed = replace(
            ac.state,
            varnas=tuple(
                replace(v, sound="ए") if v.ref == final.ref else v
                for v in ac.state.varnas
            ),
        )
        self.assertEqual(SUTRAS["1.1.39"].apply(changed), ())

    def test_churadi_tumun_attaches_to_the_sanadyanta_community(self) -> None:
        result = derive(
            DerivationState.from_forms(find_dhatus("10.0001")[0]), tumun_rules()
        )
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        rules = [s.sutra for s in result.steps]
        self.assertLess(rules.index("3.1.32"), rules.index("3.3.10"))
        self.assertLess(rules.index("7.3.86"), rules.index("3.3.10"))
        groups = {g.ref: g for g in result.state.groups}
        link = next(
            a
            for a in result.state.attachments
            if groups[a.affix].original_form == "तुमुन्"
        )
        self.assertTrue(groups[link.base].components)
        self.assertEqual(rules.count("3.3.10"), 1)

    def test_multiple_bases_receive_one_affix_each(self) -> None:
        result = derive(
            DerivationState.from_forms(
                find_dhatus("08.0010")[0], find_dhatus("01.0001")[0]
            ),
            tumun_rules(),
        )
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(sum(g.original_form == "तुमुन्" for g in result.state.groups), 2)
        self.assertEqual(
            sum(fact.sutra == "1.1.39" for fact in result.state.designations), 2
        )
        ids = [v.ref.id for v in result.state.varnas] + [
            g.ref.id for g in result.state.groups
        ]
        self.assertEqual(len(ids), len(set(ids)))

    def test_app_selection_persists_and_can_be_disabled(self) -> None:
        from streamlit.testing.v1 import AppTest
        from streamlit.testing.v1.element_tree import Element

        app = AppTest.from_file("../app.py").run(timeout=60)
        index = next(
            i
            for i, root in enumerate(load_dhatupatha())
            if root.base_index == "08.0010"
        )
        app.selectbox[0].select_index(index).run()
        self.assertTrue(app.selectbox(key="artha_choice").proto.disabled)
        self.assertIn("तुमुन्", app.selectbox(key="pratyaya_choice").options)
        app.selectbox(key="pratyaya_choice").select("तुमुन्").run()
        self.assertEqual(app.selectbox(key="artha_choice").value, "भविष्यत्कालनिर्देशकाः")
        self.assertEqual(app.selectbox(key="artha_detail").value, "भविष्यति")
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertIn("कर्तुम्", [item.value for item in app.markdown])
        html = "".join(
            item.value for item in app.get("html") if isinstance(item, Element)
        )
        self.assertIn("Introduced by 3.3.10", html)
        self.assertIn("तुमुन्", html)
        self.assertIn('href="?sutra=3.1.93"', html)
        self.assertIn('href="?sutra=1.2.46"', html)
        self.assertIn('href="?sutra=1.1.39"', html)
        app.run()
        self.assertIn("कर्तुम्", [item.value for item in app.markdown])
        app.selectbox(key="pratyaya_choice").select(None)
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertNotIn("कर्तुम्", [item.value for item in app.markdown])

    def test_app_shows_the_required_upasarga_on_its_own_card(self) -> None:
        from streamlit.testing.v1 import AppTest
        from streamlit.testing.v1.element_tree import Element

        app = AppTest.from_file("../app.py").run(timeout=60)
        index = next(
            i
            for i, root in enumerate(load_dhatupatha())
            if root.base_index == "02.0041"
        )
        app.selectbox[0].select_index(index).run()
        app.selectbox(key="pratyaya_choice").select("तुमुन्")
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertIn("अध्येतुम्", [item.value for item in app.markdown])
        html = "".join(
            item.value for item in app.get("html") if isinstance(item, Element)
        )
        self.assertIn('aria-label="अधि element"', html)
        self.assertIn(">उपसर्ग</a>", html)
