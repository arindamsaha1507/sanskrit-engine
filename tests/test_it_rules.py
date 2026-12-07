"""Practise इत् assignments and their exceptions against taught forms."""

from dataclasses import replace
from unittest import TestCase

from dhatupatha import find_dhatus
from pratyaya import Pratyaya
from step import DerivationState, Designation
from sutras import SUTRAS


class ItRulesTest(TestCase):
    def test_final_hal_and_vibhakti_protection(self) -> None:
        state = DerivationState.from_forms(
            Pratyaya("जस्", "4.1.2", vibhakti=True, taddhita=False),
            Pratyaya("अम्", "4.1.2", vibhakti=True, taddhita=False),
            Pratyaya("तस्", "3.4.78", vibhakti=True, taddhita=False),
            Pratyaya("औट्", "4.1.2", vibhakti=True, taddhita=False),
            Pratyaya("अच्", "3.3.56", vibhakti=False, taddhita=False),
            "अग्निचित्",
        )
        jas, am, tas, aut, ac, _ = state.groups
        blocks = SUTRAS["1.3.4"].apply(state)
        marks = SUTRAS["1.3.3"].apply(state)
        self.assertTrue(SUTRAS["1.3.4"].anitya)
        self.assertEqual(
            [step.targets for step in marks], [(aut.members[-1],), (ac.members[-1],)]
        )
        self.assertEqual(
            [step.targets for step in blocks],
            [(jas.members[-1],), (am.members[-1],), (tas.members[-1],)],
        )
        for block in blocks:
            self.assertIs(block.after, state)
            self.assertEqual(block.blocked_sutra, "1.3.3")
            self.assertIn("विभक्ति", block.reason)
        (initial_j,) = SUTRAS["1.3.7"].apply(state)
        self.assertEqual(initial_j.targets, (jas.members[0],))

    def test_anitya_exception_is_tied_to_its_introducing_rule(self) -> None:
        state = DerivationState.from_forms(
            Pratyaya("अत्", "5.3.12", vibhakti=True, taddhita=True),
            Pratyaya("अत्", "0.0.0", vibhakti=True, taddhita=True),
        )
        special, other = state.groups
        (mark,) = SUTRAS["1.3.3"].apply(state)
        (block,) = SUTRAS["1.3.4"].apply(state)
        self.assertEqual(mark.targets, (special.members[-1],))
        self.assertIn("5.3.12", mark.reason)
        self.assertEqual(block.targets, (other.members[-1],))

    def test_final_means_final_in_upadesha(self) -> None:
        state = DerivationState.from_forms(Pratyaya("सुँ", "4.1.2", vibhakti=True))
        after_vowel_lopa = replace(
            state,
            varnas=(state.varnas[0], replace(state.varnas[1], lupta=True)),
        )
        self.assertEqual(SUTRAS["1.3.3"].apply(after_vowel_lopa), ())
        self.assertEqual(SUTRAS["1.3.4"].apply(after_vowel_lopa), ())

    def test_root_prefix_is_one_it_group(self) -> None:
        (kr,) = find_dhatus("डुकृञ्")
        state = DerivationState.from_forms(kr, kr.aupadeshika)
        (dhatu,) = SUTRAS["1.3.1"].apply(state)
        (marker_step,) = SUTRAS["1.3.5"].apply(dhatu.after)
        marker = marker_step.after.groups[-1]
        root = state.groups[0]
        self.assertEqual(marker.members, root.members[:2])
        self.assertEqual(marker.original_form, "डु")
        self.assertEqual(
            marker_step.after.designations_for(marker.ref),
            (Designation(marker.ref, "इत्", "1.3.5"),),
        )
        self.assertTrue(
            all(not marker_step.after.designations_for(ref) for ref in marker.members)
        )
        self.assertEqual(
            marker_step.before.visible_varnas(), marker_step.after.visible_varnas()
        )
        self.assertEqual(SUTRAS["1.3.5"].apply(marker_step.after), ())
        (final,) = SUTRAS["1.3.3"].apply(marker_step.after)
        self.assertEqual(final.targets, (root.members[-1],))

    def test_each_initial_prefix_has_a_catalogue_example(self) -> None:
        for index, marker in (("01.0844", "ञि"), ("01.0425", "टु"), ("01.1151", "डु")):
            with self.subTest(index=index):
                (entry,) = find_dhatus(index)
                state = DerivationState.from_forms(entry)
                (dhatu,) = SUTRAS["1.3.1"].apply(state)
                (step,) = SUTRAS["1.3.5"].apply(dhatu.after)
                self.assertEqual(step.after.groups[-1].original_form, marker)
                self.assertEqual(
                    step.after.groups[-1].members, state.groups[0].members[:2]
                )

    def test_shah_pratyayasya_checks_affix_and_initial_position(self) -> None:
        state = DerivationState.from_forms(
            Pratyaya("ष्वुन्", "3.1.145", vibhakti=False, taddhita=False),
            Pratyaya("टिषच्", "उणादि 1.45"),
            "ष्वुन्",
        )
        (step,) = SUTRAS["1.3.6"].apply(state)
        self.assertEqual(step.targets, (state.groups[0].members[0],))
        self.assertEqual(step.after.designations_for(step.targets[0])[0].name, "इत्")

    def test_chutu_distinguishes_initial_and_retained_sounds(self) -> None:
        state = DerivationState.from_forms(
            Pratyaya("टाप्", "4.1.4"),
            Pratyaya("च्फञ्", "4.1.98", taddhita=True),
            Pratyaya("झि", "3.4.78", vibhakti=True),
            Pratyaya("चुञ्चुप्", "5.2.26", taddhita=True),
            Pratyaya("चरट्", "5.3.53", taddhita=True),
            Pratyaya("अठच्", "5.2.35", taddhita=True),
        )
        self.assertEqual(
            [step.targets for step in SUTRAS["1.3.7"].apply(state)],
            [(group.members[0],) for group in state.groups[:2]],
        )

    def test_lashakvataddhite_requires_known_non_taddhita(self) -> None:
        state = DerivationState.from_forms(
            Pratyaya("ल्युट्", "3.3.115", taddhita=False),
            Pratyaya("शप्", "3.1.68", taddhita=False),
            Pratyaya("क्त", "3.2.102", taddhita=False),
            Pratyaya("ङस्", "4.1.2", vibhakti=True, taddhita=False),
            Pratyaya("लच्", "5.2.96", taddhita=True),
            Pratyaya("क्त", "0.0.0"),
        )
        self.assertEqual(
            [step.targets for step in SUTRAS["1.3.8"].apply(state)],
            [(group.members[0],) for group in state.groups[:4]],
        )
