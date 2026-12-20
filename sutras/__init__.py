"""Index of implemented sūtras keyed by adhyāya.pāda.sūtra."""

from sutra import Sutra
from sutras._pronunciation import CitationOnly, PronunciationOnly
from sutras.adhyaya_01.pada_01.sutra_001 import VriddhirAdaich
from sutras.adhyaya_01.pada_01.sutra_002 import Adengunah
from sutras.adhyaya_01.pada_01.sutra_003 import IkoGunavriddhi
from sutras.adhyaya_01.pada_01.sutra_005 import KngitiCha
from sutras.adhyaya_01.pada_01.sutra_006 import DidhiVevitam
from sutras.adhyaya_01.pada_02.sutra_001 import GangkutadibhyoNninNgit
from sutras.adhyaya_01.pada_02.sutra_002 import VijaIt
from sutras.adhyaya_01.pada_01.sutra_008 import MukhanasikavachanoNunasikah
from sutras.adhyaya_01.pada_01.sutra_009 import TulyasyaprayatnamSavarnam
from sutras.adhyaya_01.pada_01.sutra_039 import Krinmejantah
from sutras.adhyaya_01.pada_01.sutra_046 import AdyantauTakitau
from sutras.adhyaya_01.pada_01.sutra_047 import MidachoNtyatParah
from sutras.adhyaya_01.pada_01.sutra_050 import SthaneNtaratamah
from sutras.adhyaya_01.pada_01.sutra_060 import AdarshanamLopah
from sutras.adhyaya_01.pada_01.sutra_065 import AloNtyatPurvaUpadha
from sutras.adhyaya_01.pada_01.sutra_070 import TaparasTatkalasya
from sutras.adhyaya_01.pada_01.sutra_071 import AdirAntyenaSaheta
from sutras.adhyaya_01.pada_02.sutra_027 import UkaloJjhrasvaDirghaplutah
from sutras.adhyaya_01.pada_02.sutra_046 import KrittaddhitaSamasashcha
from sutras.adhyaya_01.pada_02.varttika_vyaceh_kutaditvam import VyacehKutaditvamAnasi
from sutras.adhyaya_01.pada_03.sutra_001 import BhuvadayoDhatavah
from sutras.adhyaya_01.pada_03.sutra_002 import UpadesheAjanunasikaIt
from sutras.adhyaya_01.pada_03.sutra_003 import Halantyam
from sutras.adhyaya_01.pada_03.sutra_004 import NaVibhaktauTusmah
from sutras.adhyaya_01.pada_03.sutra_005 import AdirNitudavah
from sutras.adhyaya_01.pada_03.sutra_006 import ShahPratyayasya
from sutras.adhyaya_01.pada_03.sutra_007 import Chutu
from sutras.adhyaya_01.pada_03.sutra_008 import Lashakvataddhite
from sutras.adhyaya_01.pada_03.sutra_009 import TasyaLopah
from sutras.adhyaya_01.pada_03.varttika_ir_it import IrItSanjnaVachya
from sutras.adhyaya_01.pada_04.sutra_002 import VipratishedheParamKaryam
from sutras.adhyaya_01.pada_04.sutra_059 import UpasargahKriyayoge
from sutras.adhyaya_02.pada_04.sutra_035 import Ardhadhatuke
from sutras.adhyaya_02.pada_04.sutra_052 import AsterBhuh
from sutras.adhyaya_02.pada_04.sutra_053 import BruvoVachih
from sutras.adhyaya_02.pada_04.sutra_054 import ChakshingahKhyan
from sutras.adhyaya_02.pada_04.sutra_056 import AjerVyaghanApoh
from sutras.adhyaya_03.pada_01.sutra_001 import Pratyayah
from sutras.adhyaya_03.pada_01.sutra_002 import Parashcha
from sutras.adhyaya_03.pada_01.sutra_003 import Adyudattashcha
from sutras.adhyaya_03.pada_01.sutra_004 import AnudattauSuppitau
from sutras.adhyaya_03.pada_01.sutra_005 import GuptijkidbhyahSan
from sutras.adhyaya_03.pada_01.sutra_006 import ManbadhadanShanbhyoDirghashcha
from sutras.adhyaya_03.pada_01.sutra_032 import SanadyantaDhatavah
from sutras.adhyaya_03.pada_01.sutra_025 import SatyapadibhyahNic
from sutras.adhyaya_03.pada_01.sutra_093 import KridAting
from sutras.adhyaya_03.pada_01.sutra_095 import Krityah
from sutras.adhyaya_03.pada_01.sutra_096 import Tavyattavyaniyarah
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
from sutras.adhyaya_03.pada_04.sutra_113 import TingshitSarvadhatukam
from sutras.adhyaya_03.pada_04.sutra_114 import ArdhadhatukamSheshah
from sutras.adhyaya_06.pada_01.sutra_006 import JakshityadayahShat
from sutras.adhyaya_06.pada_01.sutra_009 import PurvoBhyasah, Sanyangoh
from sutras.adhyaya_06.pada_01.sutra_016 import Grahijyadi
from sutras.adhyaya_06.pada_01.sutra_045 import AdechaUpadesheShiti
from sutras.adhyaya_06.pada_01.sutra_050 import MinatiminotidingamLyapiCha
from sutras.adhyaya_06.pada_01.sutra_058 import SrijidrishorJhalyamAkiti
from sutras.adhyaya_06.pada_01.sutra_064 import DhatvaderShahSah
from sutras.adhyaya_06.pada_01.sutra_065 import NoNah
from sutras.adhyaya_06.pada_01.sutra_073 import Chhe
from sutras.adhyaya_06.pada_01.sutra_075 import Dirghat
from sutras.adhyaya_06.pada_01.sutra_077 import IkoYanAchi
from sutras.adhyaya_06.pada_01.sutra_078 import EchoYavayavah
from sutras.adhyaya_06.pada_01.sutra_079 import VantoYiPratyaye
from sutras.adhyaya_06.pada_01.sutra_080 import Dhatostannimittasyaiva
from sutras.adhyaya_06.pada_03.sutra_111 import DhralopePurvasyaDirghonah
from sutras.adhyaya_06.pada_03.sutra_112 import SahivahorOdAvarnasya
from sutras.adhyaya_06.pada_04.sutra_048 import AtoLopah
from sutras.adhyaya_06.pada_04.sutra_065 import Idyati
from sutras.adhyaya_06.pada_04.sutra_051 import NerAniti
from sutras.adhyaya_06.pada_04.sutra_077 import AchiShnudhatubhruvam
from sutras.adhyaya_06.pada_04.sutra_082 import ErAnekachoAsamyogapurvasya
from sutras.adhyaya_06.pada_04.sutra_089 import UdupadhayaGohah
from sutras.adhyaya_06.pada_04.sutra_092 import MitamHrasvah
from sutras.adhyaya_06.pada_04.sutra_112 import (
    DaridraArdhadhatukaLopa,
    ShnabhyastayorAtah,
)
from sutras.adhyaya_06.pada_01.sutra_101 import AkahSavarnedirghah
from sutras.adhyaya_06.pada_01.sutra_185 import TitSvaritam
from sutras.adhyaya_06.pada_01.sutra_217 import UpottamamRiti
from sutras.adhyaya_06.pada_01.varttika_satva_pratishedha import SatvaPratishedha
from sutras.adhyaya_07.pada_01.sutra_058 import IditoNumDhatoh
from sutras.adhyaya_07.pada_01.sutra_060 import MasjinashorJhali
from sutras.adhyaya_07.pada_01.sutra_061 import RadhijabhorAchi
from sutras.adhyaya_07.pada_01.sutra_062 import NetyAlitiRadheh
from sutras.adhyaya_07.pada_01.sutra_063 import RabherAshablitoh
from sutras.adhyaya_07.pada_01.sutra_064 import LabheshCha
from sutras.adhyaya_07.pada_01.sutra_101 import UpadhayashCha
from sutras.adhyaya_07.pada_02.sutra_010 import EkachaUpadesheAnudattat
from sutras.adhyaya_07.pada_02.sutra_035 import ArdhadhatukasyaIdValadeh
from sutras.adhyaya_07.pada_02.sutra_037 import GrahoAlitiDirghah
from sutras.adhyaya_07.pada_02.sutra_114 import MrijerVriddhih
from sutras.adhyaya_07.pada_02.sutra_115 import AchoNniti
from sutras.adhyaya_07.pada_02.sutra_116 import AtaUpadhayah
from sutras.adhyaya_07.pada_03.sutra_036 import PungNau
from sutras.adhyaya_07.pada_03.sutra_084 import Sarvadhatukardhadhatukayoh
from sutras.adhyaya_07.pada_03.sutra_086 import PugantalaghupadhasyaCha
from sutras.adhyaya_07.pada_04.sutra_053 import YivarnayorDidhiVevyoh
from sutras.adhyaya_07.pada_04.sutra_059 import Hrasvah
from sutras.adhyaya_07.pada_04.sutra_060 import HaladihSheshah
from sutras.adhyaya_07.pada_04.sutra_062 import KuhoshChuh
from sutras.adhyaya_07.pada_04.sutra_079 import Sanyatah
from sutras.adhyaya_08.pada_02.sutra_001 import PurvatraAsiddham
from sutras.adhyaya_08.pada_02.sutra_018 import KripoRoLah
from sutras.adhyaya_08.pada_02.sutra_029 import SkohSamyogadyorAnteCha
from sutras.adhyaya_08.pada_02.sutra_030 import ChohKuh
from sutras.adhyaya_08.pada_02.sutra_031 import HoDhah
from sutras.adhyaya_08.pada_02.sutra_032 import DaderDhatorGhah
from sutras.adhyaya_08.pada_02.sutra_034 import NahoDhah
from sutras.adhyaya_08.pada_02.sutra_036 import VrashchadibhyahShah
from sutras.adhyaya_08.pada_02.sutra_037 import EkachoBashoBhash
from sutras.adhyaya_08.pada_02.sutra_039 import JhalamJashoNte
from sutras.adhyaya_08.pada_02.sutra_040 import JhashasTathorDhoDhah
from sutras.adhyaya_08.pada_02.sutra_078 import UpadhayamCha
from sutras.adhyaya_08.pada_03.sutra_013 import DhoDheLopah
from sutras.adhyaya_08.pada_03.sutra_024 import NashchaApadantasyaJhali
from sutras.adhyaya_08.pada_03.sutra_059 import AdeshaPratyayayoh
from sutras.adhyaya_08.pada_04.sutra_001 import RashabhyamNoNahSamanapade
from sutras.adhyaya_08.pada_04.sutra_002 import AtKupvangNumVyavayePi
from sutras.adhyaya_08.pada_04.sutra_040 import StohShchunaShchuh
from sutras.adhyaya_08.pada_04.sutra_041 import ShtunaShtuh
from sutras.adhyaya_08.pada_04.sutra_053 import JhalamJashJhashi
from sutras.adhyaya_08.pada_04.sutra_055 import KhariCha
from sutras.adhyaya_08.pada_04.sutra_058 import AnusvarasyaYayiParasavarnah
from sutras.adhyaya_08.pada_04.varttika_r_varna_natva import RVarnaNatva
from sutras.ganasutras.jnapadayo_mitah import JnapadayoMitah

SUTRAS: dict[str, Sutra] = {
    sutra.sutra_id: sutra
    for sutra in (
        VriddhirAdaich(),
        Adengunah(),
        IkoGunavriddhi(),
        KngitiCha(),
        DidhiVevitam(),
        GangkutadibhyoNninNgit(),
        VijaIt(),
        MukhanasikavachanoNunasikah(),
        TulyasyaprayatnamSavarnam(),
        Krinmejantah(),
        AdyantauTakitau(),
        MidachoNtyatParah(),
        SthaneNtaratamah(),
        AdarshanamLopah(),
        AloNtyatPurvaUpadha(),
        TaparasTatkalasya(),
        AdirAntyenaSaheta(),
        UkaloJjhrasvaDirghaplutah(),
        KrittaddhitaSamasashcha(),
        BhuvadayoDhatavah(),
        UpadesheAjanunasikaIt(),
        Halantyam(),
        NaVibhaktauTusmah(),
        AdirNitudavah(),
        ShahPratyayasya(),
        Chutu(),
        Lashakvataddhite(),
        TasyaLopah(),
        VipratishedheParamKaryam(),
        UpasargahKriyayoge(),
        Ardhadhatuke(),
        AsterBhuh(),
        BruvoVachih(),
        ChakshingahKhyan(),
        AjerVyaghanApoh(),
        Pratyayah(),
        Parashcha(),
        Adyudattashcha(),
        AnudattauSuppitau(),
        GuptijkidbhyahSan(),
        ManbadhadanShanbhyoDirghashcha(),
        GupadiAya(),
        RiterIyang(),
        SanadyantaDhatavah(),
        SatyapadibhyahNic(),
        KridAting(),
        Krityah(),
        Tavyattavyaniyarah(),
        AchoYat(),
        PorAdupadhaat(),
        ShakisahoshCha(),
        GadamadacharayamashChanupasarge(),
        VahyamKaranam(),
        AryahSvamivaishyayoh(),
        TumunnvulauKriyayamKriyarthayam(),
        TingshitSarvadhatukam(),
        ArdhadhatukamSheshah(),
        PurvoBhyasah(),
        JakshityadayahShat(),
        Grahijyadi(),
        Sanyangoh(),
        AdechaUpadesheShiti(),
        MinatiminotidingamLyapiCha(),
        TitSvaritam(),
        UpottamamRiti(),
        SrijidrishorJhalyamAkiti(),
        DhatvaderShahSah(),
        NoNah(),
        Chhe(),
        Dirghat(),
        IkoYanAchi(),
        EchoYavayavah(),
        VantoYiPratyaye(),
        Dhatostannimittasyaiva(),
        AkahSavarnedirghah(),
        DhralopePurvasyaDirghonah(),
        SahivahorOdAvarnasya(),
        AtoLopah(),
        Idyati(),
        NerAniti(),
        AchiShnudhatubhruvam(),
        ErAnekachoAsamyogapurvasya(),
        UdupadhayaGohah(),
        MitamHrasvah(),
        ShnabhyastayorAtah(),
        IditoNumDhatoh(),
        MasjinashorJhali(),
        RadhijabhorAchi(),
        NetyAlitiRadheh(),
        RabherAshablitoh(),
        LabheshCha(),
        UpadhayashCha(),
        EkachaUpadesheAnudattat(),
        ArdhadhatukasyaIdValadeh(),
        GrahoAlitiDirghah(),
        MrijerVriddhih(),
        AchoNniti(),
        AtaUpadhayah(),
        PungNau(),
        Sarvadhatukardhadhatukayoh(),
        PugantalaghupadhasyaCha(),
        YivarnayorDidhiVevyoh(),
        Hrasvah(),
        HaladihSheshah(),
        KuhoshChuh(),
        Sanyatah(),
        PurvatraAsiddham(),
        KripoRoLah(),
        SkohSamyogadyorAnteCha(),
        ChohKuh(),
        HoDhah(),
        DaderDhatorGhah(),
        NahoDhah(),
        VrashchadibhyahShah(),
        EkachoBashoBhash(),
        JhalamJashoNte(),
        JhashasTathorDhoDhah(),
        UpadhayamCha(),
        DhoDheLopah(),
        NashchaApadantasyaJhali(),
        AdeshaPratyayayoh(),
        RashabhyamNoNahSamanapade(),
        AtKupvangNumVyavayePi(),
        StohShchunaShchuh(),
        ShtunaShtuh(),
        JhalamJashJhashi(),
        KhariCha(),
        AnusvarasyaYayiParasavarnah(),
    )
}

VARTTIKAS: dict[str, Sutra] = {
    rule.sutra_id: rule
    for rule in (
        IrItSanjnaVachya(),
        VyacehKutaditvamAnasi(),
        SatvaPratishedha(),
        DaridraArdhadhatukaLopa(),
        RVarnaNatva(),
        VasestavyatKartariNichCha(),
        KelimaraUpasankhyanam(),
        TakishasiYat(),
        HanoVaVadhaCha(),
    )
}

SOURCE_RULES: dict[str, Sutra] = {
    rule.sutra_id: rule
    for rule in (PronunciationOnly(), CitationOnly(), JnapadayoMitah())
}
