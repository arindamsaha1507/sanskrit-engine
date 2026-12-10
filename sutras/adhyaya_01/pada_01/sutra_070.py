"""1.1.70 तपरस्तत्कालस्य."""

from sutra import SupportingSutra
from sutras.adhyaya_01.pada_02.sutra_027 import UkaloJjhrasvaDirghaplutah


class TaparasTatkalasya(SupportingSutra):
    """Restrict a तपर vowel's ग्रहण to the same pronunciation duration.

    Both तः परो यस्मात् and तादपि परः are relevant: the vowel can precede
    the specifying त्, or follow it, as ऐच् does in वृद्धिरादैच्.
    This interprets a rule's notation; it does not shorten or lengthen sounds.
    """

    chapter, quarter, number = 1, 1, 70
    text = "तपरस्तत्कालस्य"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/1/1.1.70.htm"
    )
    description = (
        "A तपर vowel denotes itself and applicable सवर्ण sounds of the same "
        "pronunciation duration. अत् therefore does not extend to आ or अ३. "
        "तपर also includes a vowel following the specifying त्: in आत् + ऐच् "
        "(1.1.1), ऐ/औ are restricted to their two-mātrā duration, excluding "
        "pluta forms. In अत् + एङ् (1.1.2), अ is short and ए/ओ are two-mātrā. "
        "This is a restriction on interpretation, not a vowel substitution; "
        "it does not identify every ordinary त् in a word as a technical marker."
    )

    @staticmethod
    def same_duration(reference: str, candidate: str) -> bool:
        """Compare vowel duration; callers separately establish sound membership.

        Inputs use Varna.sound (pitch and nasality are stored separately).
        Equal duration alone does not establish सवर्णत्व.
        """
        duration = UkaloJjhrasvaDirghaplutah.classify(reference)
        return duration is not None and duration == UkaloJjhrasvaDirghaplutah.classify(
            candidate
        )
