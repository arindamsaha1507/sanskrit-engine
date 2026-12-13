"""Cards must preserve grammatical scope, hidden markers, and safe text."""

from dataclasses import replace
from unittest import TestCase

from cards import state_cards
from derivation_options import tumun_rules, verbal_derivation_state
from dhatupatha import find_dhatus, load_dhatupatha
from pratyaya import Pratyaya
from resolver import derive
from step import DerivationState, Designation, LopaKind
from sutras.adhyaya_01.pada_03._it import mark_it_group


class CardsTestCase(TestCase):
    def test_jnapadi_mit_tags_the_root_and_nijanta(self) -> None:
        for index, eligible in (
            ("10.0117", False),
            ("10.0118", True),
            ("10.0121", True),
            ("10.0124", True),
            ("10.0125", False),
            ("10.0325", False),
        ):
            with self.subTest(index=index):
                root = find_dhatus(index)[0]
                result = derive(DerivationState.from_forms(root))
                steps = [s for s in result.steps if s.sutra == "ganasutra.10.0493"]
                self.assertEqual(len(steps), 2 if eligible else 0)
                html = state_cards(result.state)
                self.assertEqual(html.count(">मित्<"), 2 if eligible else 0)
                if eligible:
                    lexical, suffix, derived = result.state.groups
                    self.assertEqual(
                        [s.targets for s in steps], [(lexical.ref,), (derived.ref,)]
                    )
                    self.assertIn("णिजन्त", steps[1].reason)
                    self.assertFalse(
                        any(
                            f.name == "मित्"
                            for f in result.state.designations_for(suffix.ref)
                        )
                    )
                    self.assertTrue(
                        all(s.before.varnas == s.after.varnas for s in steps)
                    )

    def test_root_and_affix_keep_separate_designations(self) -> None:
        state = DerivationState.from_forms(
            load_dhatupatha()[1], Pratyaya("तिप्", "3.4.78", vibhakti=True)
        )
        html = state_cards(state)
        root_card, affix_card = html.split("<article")[1:]
        self.assertNotIn(">धातु<", root_card)  # Not assigned until 1.3.1 applies.
        self.assertNotIn(">प्रत्यय<", root_card)
        self.assertIn(">प्रत्यय<", affix_card)
        self.assertIn(">विभक्ति<", affix_card)
        self.assertEqual(html.count('class="sv-card"'), 2)

    def test_new_tags_and_hidden_sound_keep_their_scope(self) -> None:
        initial = DerivationState.from_forms(load_dhatupatha()[1])
        result = derive(initial)
        first = result.steps[0]
        html = state_cards(first.after, previous=first.before)
        self.assertIn('धातु<span class="sv-new">new</span>', html)
        self.assertIn('href="?sutra=1.3.1"', html)
        final = state_cards(result.state)
        self.assertIn('<del lang="sa">अँ</del>', final)
        self.assertIn("लोप · hidden", final)
        self.assertIn(">इत्</a>", final)
        self.assertNotIn('class="sv-new"', final)
        self.assertIn(">एध्</div>", final)

    def test_ngit_atidesha_is_linked_on_the_affected_affix(self) -> None:
        for index, rule in (("06.0013", "1.2.1"), ("06.0009", "1.2.2")):
            with self.subTest(rule=rule):
                root = find_dhatus(index)[0]
                result = derive(verbal_derivation_state(root), tumun_rules())
                step = next(step for step in result.steps if step.sutra == rule)
                html = state_cards(step.after, previous=step.before)
                card_parts = html.split("<article")[1:]
                (affix_card,) = (
                    part for part in card_parts if 'aria-label="तुमुन् element"' in part
                )
                for part in card_parts:
                    if part != affix_card:
                        self.assertNotIn("Treated as ङित्", part)
                self.assertIn(f'href="?sutra={rule}"', affix_card)
                self.assertIn(
                    f'aria-label="Treated as ङित् under {rule}; newly assigned"',
                    affix_card,
                )
                self.assertIn(f"अतिदेश · {rule}</span>", affix_card)
                self.assertIn(f"अतिदेश · {rule}</span>", state_cards(result.state))
                self.assertIn(">ङित्</span>", affix_card)
                self.assertNotIn(">ङ्</del>", affix_card)
                if rule == "1.2.1":
                    self.assertIn(
                        "The base is treated as कुटादि before this affix", affix_card
                    )
                    self.assertIn("अतिदेश · वार्त्तिक", affix_card)
                    self.assertIn(
                        "https://ashtadhyayi.com/balamanorama/48?scroll=balamanorama-82021",
                        affix_card,
                    )

    def test_multi_sound_marker_is_inside_its_parent(self) -> None:
        initial = DerivationState.from_forms("डुपचँष्")
        state = mark_it_group(initial, initial.groups[0].members[:2], "डु", "1.3.5")
        marker = replace(state.groups[-1], elision=LopaKind.LOPA)
        state = replace(state, groups=(state.groups[0], marker))
        html = state_cards(state)
        self.assertEqual(html.count('class="sv-card"'), 1)
        self.assertIn('<del lang="sa">डु</del>', html)
        self.assertIn(">पचँष्</div>", html)

    def test_whole_element_lopa_and_ungrouped_sounds(self) -> None:
        state = DerivationState.from_forms(Pratyaya("सुँ", "4.1.2", vibhakti=True))
        state = replace(state, groups=(replace(state.groups[0], elision=LopaKind.LUK),))
        html = state_cards(state)
        self.assertIn(">∅</div>", html)
        self.assertIn(">प्रत्यय<", html)
        loose = replace(state, groups=(), designations=())
        self.assertEqual(state_cards(loose).count('class="sv-card"'), len(loose.varnas))

    def test_text_and_attributes_are_escaped(self) -> None:
        state = DerivationState.from_forms("अ")
        group = replace(state.groups[0], original_form='<script>alert("x")</script>')
        state = replace(
            state,
            groups=(group,),
            designations=(Designation(group.ref, "<img src=x>", '" onmouseover="x'),),
        )
        html = state_cards(state)
        self.assertNotIn("<script>", html)
        self.assertNotIn("<img", html)
        self.assertIn("&lt;img src=x&gt;", html)
        self.assertIn("&quot; onmouseover=&quot;x", html)

    def test_original_svara_reference_persists_through_derivation(self) -> None:
        from dhatupatha import find_dhatus

        root = find_dhatus("01.0002")[0]
        initial = DerivationState.from_forms(root)
        final = derive(initial).state
        for state in (initial, final):
            html = state_cards(state)
            self.assertIn('Original dhātu <span lang="sa">एधँ॒</span>', html)
            self.assertIn(">Vidyut</a>", html)
        self.assertEqual(root.aupadeshika, "एधँ")
        self.assertIn(">एध्</div>", state_cards(final))

    def test_checked_reference_and_mismatching_source_fallback(self) -> None:
        from dhatupatha import find_dhatus, original_dhatu_reference

        checked = find_dhatus("02.0040")[0]
        self.assertEqual(original_dhatu_reference(checked), checked.svara_reference)
        html = state_cards(DerivationState.from_forms(checked))
        self.assertIn("इ॒ण्</span>", html)
        self.assertIn(">Sanskrit Documents</a>", html)
        root = replace(find_dhatus("01.0002")[0], aupadeshika="अँ")
        reference = original_dhatu_reference(root)
        self.assertEqual(reference.aupadeshika, "अँ")
        self.assertEqual(reference.source_name, "Ashtadhyayi.com")
        accented = replace(root, aupadeshika="अँ॑")
        self.assertEqual(original_dhatu_reference(accented).aupadeshika, "अँ॑")
