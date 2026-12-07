"""Check that the trace distinguishes sound elision from प्रत्यय elision."""

from dataclasses import replace
from unittest import TestCase

from step import (
    Attachment,
    DerivationState,
    Designation,
    ElementRef,
    LopaKind,
    Step,
    VarnaGroup,
)
from sutras import SUTRAS


class StepTest(TestCase):
    def test_sup_attachment_and_elision(self) -> None:
        initial = DerivationState.from_forms("अनु", "सुँ")
        anu, su = initial.groups
        _, nasal_u = su.members
        pada_ref = ElementRef(7)
        pada = VarnaGroup(pada_ref, anu.members + su.members, "अनु + सुँ")
        attached = replace(
            initial,
            groups=initial.groups + (pada,),
            designations=(
                Designation(anu.ref, "अव्यय", "1.1.37"),
                Designation(su.ref, "उपदेश", "0.0.0"),
            ),
            attachments=(Attachment(anu.ref, su.ref),),
        )
        designated = replace(
            attached,
            designations=attached.designations
            + (Designation(pada_ref, "पद", "1.4.14"),),
        )
        pada_step = Step("1.4.14", attached, designated, (pada_ref,), "सुप्-ending group")
        (it_step,) = SUTRAS["1.3.2"].apply(pada_step.after)
        marked = it_step.after
        self.assertEqual(it_step.targets, (nasal_u,))
        (it_lopa_step,) = SUTRAS["1.3.9"].apply(marked)
        self.assertEqual(it_lopa_step.targets, (nasal_u,))
        self.assertEqual(it_lopa_step.supporting_sutras, ("1.3.2",))
        it_lopa = it_lopa_step.after
        final = replace(it_lopa, groups=(anu, replace(su, elision=LopaKind.LUK), pada))
        luk_step = Step("2.4.82", it_lopa, final, (su.ref,), "Elide सुप् after अव्यय")
        pada_after_luk = Step(
            "1.1.62",
            final,
            final,
            (pada_ref,),
            "The elided सुप् still supports पद-संज्ञा",
            ("1.4.14",),
        )

        self.assertEqual(
            pada_step.before.visible_varnas(), pada_step.after.visible_varnas()
        )
        self.assertEqual(
            [varna.sound for varna in luk_step.before.visible_varnas(su)], ["स्"]
        )
        self.assertEqual(luk_step.after.visible_varnas(su), ())
        self.assertEqual(len(luk_step.after.varnas), 5)
        self.assertTrue(luk_step.after.varnas[-1].lupta)
        self.assertEqual(luk_step.after.groups[1].elision, LopaKind.LUK)
        self.assertEqual(luk_step.after.attachments, attached.attachments)
        self.assertEqual(luk_step.after.designations_for(pada_ref)[0].name, "पद")
        self.assertEqual(pada_after_luk.before, pada_after_luk.after)
        self.assertEqual(pada_after_luk.supporting_sutras, ("1.4.14",))

    def test_akshara_split_preserves_varna_annotations(self) -> None:
        state = DerivationState.from_forms("ओँहा॒ङ्", "च॒क्षिँ॒ङ्", "अँ३॑")
        self.assertEqual(
            [(v.sound, v.nasalized, v.svara) for v in state.varnas],
            [
                ("ओ", True, None),
                ("ह्", False, None),
                ("आ", False, "॒"),
                ("ङ्", False, None),
                ("च्", False, None),
                ("अ", False, "॒"),
                ("क्", False, None),
                ("ष्", False, None),
                ("इ", True, "॒"),
                ("ङ्", False, None),
                ("अ३", True, "॑"),
            ],
        )
        refs = {varna.ref for varna in state.varnas} | {
            group.ref for group in state.groups
        }
        self.assertEqual(len(refs), len(state.varnas) + len(state.groups))
        self.assertEqual(state.groups[0].original_form, "ओँहा॒ङ्")
        with self.assertRaises(ValueError):
            DerivationState.from_forms("-")
