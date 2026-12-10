"""Source-backed णिच् introduction and its integration with इत्-lopa."""

from dataclasses import replace
from unittest import TestCase

from audit import derive_dhatu
from cards import state_cards
from dhatupatha import find_dhatus
from pratipadika import Pratipadika
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState, LopaKind
from sutras import SUTRAS
from sutras.adhyaya_03.pada_01.sutra_025 import NAMED_BASES, SatyapadibhyahNic


class NicTest(TestCase):
    def test_cur_introduces_one_attached_affix_and_elides_both_markers(self) -> None:
        root = find_dhatus("10.0001")[0]
        initial = DerivationState.from_forms(root)
        self.assertEqual(SUTRAS["3.1.25"].apply(initial), ())  # Wait for धातु-संज्ञा.
        result = derive(initial)
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        (introduction,) = [s for s in result.steps if s.sutra == "3.1.25"]
        root_group, affix = introduction.after.groups
        self.assertEqual(affix.original_form, "णिच्")
        self.assertEqual(
            affix.pratyaya.introduced_by if affix.pratyaya else None, "3.1.25"
        )
        self.assertEqual(
            [(link.base, link.affix) for link in result.state.attachments],
            [(root_group.ref, affix.ref)],
        )
        self.assertEqual(
            {f.name for f in introduction.after.designations_for(affix.ref)},
            {"उपदेश"},
        )
        self.assertTrue(
            all(
                f.sutra == "3.1.25"
                for f in introduction.after.designations_for(affix.ref)
            )
        )
        final_affix = next(g for g in result.state.groups if g.ref == affix.ref)
        self.assertEqual(render_varnas(result.state.visible_varnas(final_affix)), "इ")
        last = next(s for s in reversed(result.steps) if s.sutra == "1.3.9")
        self.assertEqual(last.sutra, "1.3.9")
        self.assertEqual(set(last.targets), {affix.members[0], affix.members[-1]})
        self.assertEqual(render_varnas(result.state.visible_varnas()), "चुरि")
        self.assertIn(">प्रत्यय", state_cards(result.state))
        self.assertEqual(SUTRAS["3.1.25"].apply(result.state), ())
        elided = replace(
            result.state,
            groups=(root_group, replace(final_affix, elision=LopaKind.LOPA)),
        )
        self.assertEqual(SUTRAS["3.1.25"].apply(elided), ())

    def test_num_preparation_and_optional_branch(self) -> None:
        initial = DerivationState.from_forms(find_dhatus("10.0002")[0])
        result = derive(initial)
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        rules = [step.sutra for step in result.steps]
        self.assertLess(rules.index("7.1.58"), rules.index("3.1.25"))
        step = next(s for s in result.steps if s.sutra == "3.1.25")
        self.assertIn("optional", step.reason)
        self.assertEqual(
            SatyapadibhyahNic(include_optional=False).apply(step.before), ()
        )

    def test_unlisted_roots_and_unclassified_spellings_do_not_get_nic(self) -> None:
        for state in (
            DerivationState.from_forms(find_dhatus("01.0002")[0]),
            DerivationState.from_forms("चुर्"),
            DerivationState.from_forms("पाश"),
            DerivationState.from_forms(Pratipadika("पाश")),
            DerivationState.from_forms(Pratipadika("घट", dhatvartha=True)),
            DerivationState.from_forms(Pratipadika("त्वच्", dhatvartha=True)),
        ):
            with self.subTest(state=state):
                result = derive(state)
                self.assertNotIn("3.1.25", [s.sutra for s in result.steps])

    def test_named_nominals_in_verbal_use_and_satyapa_nipatana(self) -> None:
        for form in NAMED_BASES:
            with self.subTest(form=form):
                initial = DerivationState.from_forms(Pratipadika(form, dhatvartha=True))
                (step,) = SUTRAS["3.1.25"].apply(initial)
                base, affix = step.after.groups
                expected = "सत्याप्" if form == "सत्य" else form
                self.assertEqual(
                    render_varnas(step.after.visible_varnas(base)), expected
                )
                self.assertEqual(render_varnas(step.after.visible_varnas(affix)), "णिच्")
                self.assertEqual(base.original_form, form)
                self.assertEqual(SUTRAS["3.1.25"].apply(step.after), ())

    def test_two_bases_allocate_unique_ids_and_keep_affixes_in_order(self) -> None:
        initial = DerivationState.from_forms(
            find_dhatus("10.0001")[0], find_dhatus("10.0002")[0]
        )
        result = derive(initial)
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(len(result.state.attachments), 2)
        ids = [v.ref.id for v in result.state.varnas] + [
            g.ref.id for g in result.state.groups
        ]
        self.assertEqual(len(ids), len(set(ids)))
        for link in result.state.attachments:
            base = next(g for g in result.state.groups if g.ref == link.base)
            affix = next(g for g in result.state.groups if g.ref == link.affix)
            base_end = max(
                i for i, v in enumerate(result.state.varnas) if v.ref in base.members
            )
            affix_start = min(
                i for i, v in enumerate(result.state.varnas) if v.ref in affix.members
            )
            self.assertEqual(affix_start, base_end + 1)

    def test_audit_stops_before_pratyaya_introduction(self) -> None:
        root = find_dhatus("10.0002")[0]
        actual, steps, stop = derive_dhatu(root)
        self.assertEqual(actual, root.dhatu)
        self.assertIs(stop, StopReason.SETTLED)
        self.assertNotIn("3.1.25", [s.sutra for s in steps])

    def test_blocked_it_proposal_does_not_starve_affix_introduction(self) -> None:
        from pratyaya import Pratyaya

        state = DerivationState.from_forms(
            find_dhatus("10.0001")[0],
            Pratyaya("जस्", "4.1.2", vibhakti=True, taddhita=False),
        )
        result = derive(state)
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(sum(s.sutra == "3.1.25" for s in result.steps), 1)
        self.assertTrue(any(r.blocks for r in result.rounds))

    def test_app_trace_shows_nic_as_a_separate_card(self) -> None:
        from streamlit.testing.v1 import AppTest
        from streamlit.testing.v1.element_tree import Element
        from dhatupatha import load_dhatupatha

        app = AppTest.from_file("../app.py").run(timeout=60)
        index = next(
            i
            for i, root in enumerate(load_dhatupatha())
            if root.base_index == "10.0001"
        )
        app.selectbox[0].select_index(index)
        app.button[0].click().run()
        self.assertFalse(app.exception)
        html = "".join(
            item.value for item in app.get("html") if isinstance(item, Element)
        )
        self.assertIn("Introduced by 3.1.25", html)
        self.assertIn(">णिच्</div>", html)
        self.assertIn(">इ</div>", html)
        self.assertIn(">प्रत्यय", html)
        self.assertIn("चुरि", [item.value for item in app.markdown])
