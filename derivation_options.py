"""Shared rule selection for the interactive derivation and audits."""

from sutra import Sutra
from sutras import SOURCE_RULES, SUTRAS, VARTTIKAS
from sutras.adhyaya_02.pada_04.sutra_052 import AsterBhuh
from sutras.adhyaya_02.pada_04.sutra_053 import BruvoVachih
from sutras.adhyaya_02.pada_04.sutra_054 import ChakshingahKhyan
from sutras.adhyaya_03.pada_03.sutra_010 import TumunnvulauKriyayamKriyarthayam


def tumun_rules() -> tuple[Sutra, ...]:
    return (
        *(
            rule
            for key, rule in SUTRAS.items()
            if key not in {"2.4.52", "2.4.53", "2.4.54", "3.3.10"}
        ),
        *VARTTIKAS.values(),
        *SOURCE_RULES.values(),
        AsterBhuh(purpose_infinitive=True),
        BruvoVachih(purpose_infinitive=True),
        ChakshingahKhyan(purpose_infinitive=True),
        TumunnvulauKriyayamKriyarthayam(purpose_infinitive=True),
    )
