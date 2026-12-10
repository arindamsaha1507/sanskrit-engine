"""1.1.71 आदिरन्त्येन सहेता."""

from pratyahara import adir_antyena_sah_eta
from step import RuleExplanation
from sutra import SupportingSutra


class AdirAntyenaSaheta(SupportingSutra):
    chapter, quarter, number = 1, 1, 71
    text = "आदिरन्त्येन सहेता"
    source_url = "https://ashtadhyayi.com/sutraani/sk2"
    description = (
        "In the Māheśvara sūtras, read from the initial sound to the final इत् "
        "specified by the pratyāhāra. Include the initial sound and skip every "
        "row-ending इत्. For example, अच् starts at अ and ends at the च् "
        "marker, so it includes ए and excludes ह्. The इत् are delimiters "
        "supplied with the rows. Their "
        "general grammatical treatment is explained under 1.3.2–1.3.9."
    )

    expand = staticmethod(adir_antyena_sah_eta)

    def membership(
        self, sound: str, name: str, start: str, end: str
    ) -> RuleExplanation:
        reading = self.expand(start, end)[0]
        return self.detail(
            f"{sound} is in {name}, which reads from {start} through row "
            f"{reading.end_row} at marker {end}. The members used here are "
            f"{', '.join(dict.fromkeys(reading.sounds))}."
        )
