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
    Varna,
    VarnaGroup,
)
from sutras import SUTRAS


class StepTest(TestCase):
    def test_sup_attachment_and_elision(self) -> None:
        a, n, u, s, nasal_u, anu_ref, su_ref, pada_ref = map(ElementRef, range(8))
        anu = VarnaGroup(anu_ref, (a, n, u), "अनु")
        su = VarnaGroup(su_ref, (s, nasal_u), "सुँ")
        pada = VarnaGroup(pada_ref, anu.members + su.members, "अनु + सुँ")
        attached = DerivationState(
            varnas=(
                Varna(a, "अ"),
                Varna(n, "न्"),
                Varna(u, "उ"),
                Varna(s, "स्"),
                Varna(nasal_u, "उ", nasalized=True),
            ),
            groups=(anu, su, pada),
            designations=(
                Designation(anu_ref, "अव्यय", "1.1.37"),
                Designation(su_ref, "उपदेश", "0.0.0"),
            ),
            attachments=(Attachment(anu_ref, su_ref),),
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
        it_lopa = replace(
            marked,
            varnas=marked.varnas[:-1] + (replace(marked.varnas[-1], lupta=True),),
        )
        final = replace(it_lopa, groups=(anu, replace(su, elision=LopaKind.LUK), pada))
        luk_step = Step("2.4.82", it_lopa, final, (su_ref,), "Elide सुप् after अव्यय")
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
