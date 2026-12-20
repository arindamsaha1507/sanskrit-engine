"""Shared inputs and rule selection for interactive derivations and audits."""

from dataclasses import replace

from dhatupatha import Dhatu
from step import DerivationState, Designation
from sutra import Sutra
from sutras import SOURCE_RULES, SUTRAS, VARTTIKAS
from sutras.adhyaya_02.pada_04.sutra_052 import AsterBhuh
from sutras.adhyaya_02.pada_04.sutra_053 import BruvoVachih
from sutras.adhyaya_02.pada_04.sutra_054 import ChakshingahKhyan
from sutras.adhyaya_02.pada_04.sutra_056 import AjerVyaghanApoh
from sutras.adhyaya_03.pada_01.sutra_096 import (
    KrtyaAffix,
    TavyaAffix,
    TavyaHeadingAffix,
    Tavyattavyaniyarah,
)
from sutras.adhyaya_03.pada_01.sutra_097 import AchoYat
from sutras.adhyaya_03.pada_01.sutra_098 import PorAdupadhaat
from sutras.adhyaya_03.pada_01.sutra_099 import ShakisahoshCha
from sutras.adhyaya_03.pada_01.sutra_100 import GadamadacharayamashChanupasarge
from sutras.adhyaya_03.pada_01.sutra_028 import GupadiAya
from sutras.adhyaya_03.pada_01.sutra_029 import RiterIyang
from sutras.adhyaya_03.pada_01.sutra_102 import VahyamKaranam
from sutras.adhyaya_03.pada_01.sutra_103 import AryahSvamivaishyayoh
from sutras.adhyaya_03.pada_01.varttikas_097 import HanoVaVadhaCha, TakishasiYat
from sutras.adhyaya_03.pada_01.varttikas_096 import (
    KelimaraUpasankhyanam,
    VasestavyatKartariNichCha,
)
from sutras.adhyaya_03.pada_03.sutra_010 import TumunnvulauKriyayamKriyarthayam
from sutras.adhyaya_06.pada_01.sutra_050 import MinatiminotidingamLyapiCha
from sutras.adhyaya_06.pada_04.sutra_112 import DaridraArdhadhatukaLopa


def verbal_derivation_state(entry: Dhatu) -> DerivationState:
    prefix = entry.required_upasarga
    if prefix is None:
        return DerivationState.from_forms(entry)

    # The lexical prefix is in क्रियायोग with the root (1.4.59), and 1.4.80
    # places it before the root. Keep it as its own element throughout sandhi.
    state = DerivationState.from_forms(prefix, entry)
    bearer = state.groups[0].ref
    designations = [Designation(bearer, "उपसर्ग", "1.4.59")]
    if prefix == "आङ्":
        designations.append(Designation(bearer, "उपदेश", "0.0.0"))
    return replace(state, designations=(*state.designations, *designations))


def _ardhadhatuka_rules(affix: str) -> tuple[Sutra, ...]:
    return (
        *(
            rule
            for key, rule in SUTRAS.items()
            if key
            not in {
                "2.4.52",
                "2.4.53",
                "2.4.54",
                "2.4.56",
                "3.1.28",
                "3.1.29",
                "3.1.96",
                "3.1.97",
                "3.1.98",
                "3.1.99",
                "3.1.100",
                "3.1.102",
                "3.1.103",
                "3.3.10",
                "6.1.50",
            }
        ),
        *(
            rule
            for rule in VARTTIKAS.values()
            if not isinstance(rule, (DaridraArdhadhatukaLopa, TavyaHeadingAffix))
        ),
        *SOURCE_RULES.values(),
        AsterBhuh(intended_affix=affix),
        BruvoVachih(intended_affix=affix),
        ChakshingahKhyan(intended_affix=affix),
        AjerVyaghanApoh(intended_affix=affix),
        MinatiminotidingamLyapiCha(anticipate_ech=affix != "केलिमर्"),
        DaridraArdhadhatukaLopa(intended_affix=affix),
    )


def tumun_rules() -> tuple[Sutra, ...]:
    return (
        *_ardhadhatuka_rules("तुमुन्"),
        TumunnvulauKriyayamKriyarthayam(purpose_infinitive=True),
    )


def krtya_rules(
    affix: KrtyaAffix, *, sense: str | None = None, include_ayadi: bool = True
) -> tuple[Sutra, ...]:
    rules = _ardhadhatuka_rules(affix)
    if affix == "यत्":
        return (
            *rules,
            GupadiAya(selected=include_ayadi),
            RiterIyang(selected=include_ayadi),
            AchoYat(selected=True),
            VahyamKaranam(sense=sense),
            PorAdupadhaat(selected=True),
            ShakisahoshCha(selected=True),
            GadamadacharayamashChanupasarge(selected=True),
            AryahSvamivaishyayoh(sense=sense),
            TakishasiYat(selected=True),
            HanoVaVadhaCha(selected=True),
        )
    return (*rules, Tavyattavyaniyarah(affix=affix))


def tavya_rules(affix: TavyaAffix = "तव्य") -> tuple[Sutra, ...]:
    return krtya_rules(affix)


def kartari_tavyat_rules() -> tuple[Sutra, ...]:
    return (*_ardhadhatuka_rules("तव्यत्"), VasestavyatKartariNichCha(kartari=True))


def kelimar_rules() -> tuple[Sutra, ...]:
    return (*_ardhadhatuka_rules("केलिमर्"), KelimaraUpasankhyanam(kelimar=True))
