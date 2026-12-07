"""Index of executable sūtras keyed by adhyāya.pāda.sūtra."""

from sutra import Sutra
from sutras.adhyaya_01.pada_03.sutra_001 import BhuvadayoDhatavah
from sutras.adhyaya_01.pada_03.sutra_002 import UpadesheAjanunasikaIt

SUTRAS: dict[str, Sutra] = {
    sutra.sutra_id: sutra for sutra in (BhuvadayoDhatavah(), UpadesheAjanunasikaIt())
}
