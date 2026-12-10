"""Designation provenance and structural सनाद्यन्त grouping."""

from unittest import TestCase

from xml.etree.ElementTree import fromstring

from cards import state_cards
from dhatupatha import find_dhatus
from pratipadika import Pratipadika
from pratyaya import Pratyaya
from resolver import StopReason, derive
from step import DerivationState
from sutras import SUTRAS


class SanadiTest(TestCase):
    def test_nic_designations_and_nested_card(self) -> None:
        result = derive(DerivationState.from_forms(find_dhatus("10.0001")[0]))
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        state = result.state
        parent = next(g for g in state.groups if g.components)
        base, affix = parent.components
        self.assertIn(
            ("धातु", "3.1.32"),
            [(f.name, f.sutra) for f in state.designations_for(parent.ref)],
        )
        self.assertIn(
            ("प्रत्यय", "3.1.1"),
            [(f.name, f.sutra) for f in state.designations_for(affix)],
        )
        self.assertIn(
            ("सनादि", "3.1.32"),
            [(f.name, f.sutra) for f in state.designations_for(affix)],
        )
        self.assertNotIn("धातु", [f.name for f in state.designations_for(affix)])
        root = next(g for g in state.groups if g.ref == base)
        self.assertEqual(
            set(parent.members),
            set(root.members)
            | set(next(g for g in state.groups if g.ref == affix).members),
        )
        self.assertEqual(SUTRAS["3.1.32"].apply(state), ())
        self.assertEqual(derive(state).steps, ())
        rules = [s.sutra for s in result.steps]
        self.assertLess(rules.index("3.1.1"), rules.index("1.3.7"))
        soup = fromstring(state_cards(state))
        self.assertEqual(len(soup.findall("./article")), 1)
        self.assertEqual(len(soup.findall('.//div[@class="sv-components"]/article')), 2)
        self.assertEqual(len(soup.findall('.//div[@class="sv-original"]')), 2)
        self.assertEqual(
            len(
                soup.findall('.//div[@class="sv-components"]//a[@href="?sutra=3.1.1"]')
            ),
            1,
        )

    def test_two_communities_remain_separate(self) -> None:
        result = derive(
            DerivationState.from_forms(
                find_dhatus("10.0001")[0], find_dhatus("10.0002")[0]
            )
        )
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        groups = [g for g in result.state.groups if g.components]
        self.assertEqual(len(groups), 2)
        self.assertFalse(set(groups[0].members) & set(groups[1].members))
        self.assertEqual(
            len(fromstring(state_cards(result.state)).findall("./article")),
            2,
        )

    def test_nominal_base_also_becomes_derived_dhatu(self) -> None:
        result = derive(DerivationState.from_forms(Pratipadika("पाश", dhatvartha=True)))
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(len([g for g in result.state.groups if g.components]), 1)

    def test_no_grouping_from_adjacency_or_affix_spelling_alone(self) -> None:
        state = DerivationState.from_forms(
            find_dhatus("10.0001")[0], Pratyaya("णिच्", "3.1.25")
        )
        self.assertEqual(SUTRAS["3.1.32"].apply(state), ())
        state = DerivationState.from_forms("पाश")
        state = state.attach_pratyaya(state.groups[0], Pratyaya("णिच्", "4.1.2"))
        state = SUTRAS["3.1.1"].apply(state)[0].after
        self.assertEqual(SUTRAS["3.1.32"].apply(state), ())

    def test_all_requested_entries_are_available(self) -> None:
        for number in (1, 2, 3, 4, 5, 32):
            self.assertIn(f"3.1.{number}", SUTRAS)

    def test_existing_session_recalculates_with_current_rules(self) -> None:
        from streamlit.testing.v1 import AppTest
        from streamlit.testing.v1.element_tree import Element

        root = find_dhatus("10.0001")[0]
        old_result = derive(
            DerivationState.from_forms(root),
            rules=[rule for key, rule in SUTRAS.items() if key != "3.1.32"],
        )
        self.assertFalse(any(g.components for g in old_result.state.groups))
        app = AppTest.from_file("../app.py")
        app.session_state["derivation_result"] = (root, old_result)
        app.run(timeout=60)
        self.assertFalse(app.exception)
        html = "".join(
            item.value for item in app.get("html") if isinstance(item, Element)
        )
        tree = fromstring("<main>" + html + "</main>")
        tags = tree.findall('.//article/div[@class="sv-tags"]/a[@href="?sutra=3.1.32"]')
        self.assertTrue(any(tag.text == "धातु" for tag in tags))
        self.assertEqual(app.session_state["derivation_root"], root)
        self.assertNotIn("derivation_result", app.session_state)
        app.run()
        self.assertFalse(app.exception)
        self.assertTrue(
            any(
                "sv-components" in item.value
                for item in app.get("html")
                if isinstance(item, Element)
            )
        )
