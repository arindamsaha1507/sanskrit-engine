"""Scope, marker retention and card integration for 3.4.113–114."""

from dataclasses import replace
from unittest import TestCase

from cards import state_cards
from dhatupatha import find_dhatus
from pratipadika import Pratipadika
from pratyaya import Pratyaya
from resolver import StopReason, derive
from step import DerivationState, Designation
from sutras import SUTRAS


class DhatuAffixDesignationsTest(TestCase):
    def test_nic_is_ardhadhatuka_inside_derived_dhatu(self) -> None:
        result = derive(DerivationState.from_forms(find_dhatus("10.0001")[0]))
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        affix = next(g for g in result.state.groups if g.pratyaya)
        facts = result.state.designations_for(affix.ref)
        self.assertIn(("आर्धधातुक", "3.4.114"), [(f.name, f.sutra) for f in facts])
        self.assertNotIn("सार्वधातुक", [f.name for f in facts])
        parent = next(g for g in result.state.groups if g.components)
        self.assertNotIn(
            "आर्धधातुक", [f.name for f in result.state.designations_for(parent.ref)]
        )
        html = state_cards(result.state)
        self.assertIn('href="?sutra=3.4.114"', html)
        self.assertIn('sv-tag--affix" title="3.4.114"', html)
        self.assertEqual(derive(result.state).steps, ())

    def test_ting_and_shit_are_sarvadhatuka_after_marker_lopa(self) -> None:
        for affix in (
            Pratyaya("तिप्", "3.4.78", vibhakti=True),
            Pratyaya("शप्", "3.1.68", dhatoh=True, taddhita=False),
        ):
            with self.subTest(affix=affix):
                result = derive(DerivationState.from_forms(affix))
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                facts = result.state.designations_for(result.state.groups[0].ref)
                self.assertIn(
                    ("सार्वधातुक", "3.4.113"), [(f.name, f.sutra) for f in facts]
                )
                self.assertNotIn("आर्धधातुक", [f.name for f in facts])
                self.assertIn("1.3.9", [s.sutra for s in result.steps])

    def test_remainder_and_pending_shit(self) -> None:
        state = DerivationState.from_forms(
            Pratyaya("शप्", "3.1.68", dhatoh=True, taddhita=False)
        )
        self.assertEqual(SUTRAS["3.4.114"].apply(state), ())
        for form, source in (("तुमुन्", "3.3.10"), ("क्त", "3.2.102")):
            result = derive(DerivationState.from_forms(Pratyaya(form, source)))
            self.assertIs(result.stop_reason, StopReason.SETTLED)
            self.assertIn(
                "आर्धधातुक",
                [
                    f.name
                    for f in result.state.designations_for(result.state.groups[0].ref)
                ],
            )

    def test_nominal_and_unknown_affixes_are_not_classified(self) -> None:
        for affix in (
            Pratyaya("शस्", "4.1.2", vibhakti=True),
            Pratyaya("सन्", "3.1.5"),
            Pratyaya("तिप्", "0.0.0"),
            Pratyaya("क्त", "3.2.102", dhatoh=False),
        ):
            with self.subTest(affix=affix):
                initial = DerivationState.from_forms(find_dhatus("01.0002")[0], affix)
                result = derive(initial)
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertFalse(
                    any(
                        f.name in {"सार्वधातुक", "आर्धधातुक"}
                        for f in result.state.designations
                    )
                )

    def test_krt_requires_the_dhatoh_heading_and_excludes_ting(self) -> None:
        for affix in (
            Pratyaya("तिप्", "3.4.78", vibhakti=True),
            Pratyaya("णिच्", "3.1.25", dhatoh=True),
            Pratyaya("शप्", "3.1.68", dhatoh=True),
            Pratyaya("क्त", "3.2.102", dhatoh=False),
        ):
            with self.subTest(affix=affix):
                result = derive(DerivationState.from_forms(affix))
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertNotIn(
                    "कृत्", [fact.name for fact in result.state.designations]
                )

    def test_pratipadika_covers_attached_taddhita_and_designated_samasa(self) -> None:
        state = DerivationState.from_forms(Pratipadika("उपगु"), "राजपुरुष")
        base, compound = state.groups
        state = state.attach_pratyaya(base, Pratyaya("अण्", "4.1.92", taddhita=True))
        affix = state.attachments[0].affix
        state = replace(
            state,
            designations=(
                *state.designations,
                Designation(compound.ref, "समास", "2.2.8"),
            ),
        )
        result = derive(state)
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        stem = next(g for g in result.state.groups if g.components == (base.ref, affix))
        self.assertEqual(
            {
                fact.bearer
                for fact in result.state.designations
                if fact.sutra == "1.2.46"
            },
            {stem.ref, compound.ref},
        )
        self.assertEqual(derive(result.state).steps, ())
