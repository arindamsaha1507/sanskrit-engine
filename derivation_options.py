"""Shared rule selection for the interactive derivation and audits."""

from sutra import Sutra
from sutras import SOURCE_RULES, SUTRAS, VARTTIKAS
from sutras.adhyaya_03.pada_03.sutra_010 import TumunnvulauKriyayamKriyarthayam


def tumun_rules() -> tuple[Sutra, ...]:
    return (
        *(rule for key, rule in SUTRAS.items() if key != "3.3.10"),
        *VARTTIKAS.values(),
        *SOURCE_RULES.values(),
        TumunnvulauKriyayamKriyarthayam(purpose_infinitive=True),
    )
