"""1.1.3 इको गुणवृद्धी."""

from sutra import SupportingSutra

# Replacement spellings used by the engine include the associated र्/ल्
# treatment. Those consonants are not themselves गुण/वृद्धि vowels.
IK_GUNA = {
    "इ": ("ए",),
    "ई": ("ए",),
    "उ": ("ओ",),
    "ऊ": ("ओ",),
    "ऋ": ("अ", "र्"),
    "ॠ": ("अ", "र्"),
    "ऌ": ("अ", "ल्"),
}
IK_VRIDDHI = {
    "इ": ("ऐ",),
    "ई": ("ऐ",),
    "उ": ("औ",),
    "ऊ": ("औ",),
    "ऋ": ("आ", "र्"),
    "ॠ": ("आ", "र्"),
    "ऌ": ("आ", "ल्"),
}


class IkoGunavriddhi(SupportingSutra):
    """Supply इक् as the substitution target when guṇa/vṛddhi is prescribed.

    This is a परिभाषा, not an independent replacement operation. Explicit
    targets such as अच् in 7.2.115 and अ in 7.2.116 retain their own scope.
    """

    chapter, quarter, number = 1, 1, 3
    text = "इको गुणवृद्धी"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/1/1.1.3.htm"
    )
    description = (
        "Where गुण or वृद्धि is prescribed by name without a more specific "
        "original, understand इक् as the original to be replaced: इ, उ, ऋ, ऌ "
        "and their applicable long counterparts. Thus 7.3.84 targets final इक् "
        "and 7.3.86 targets the relevant इक् उपधा. This does not restrict the "
        "explicit अच् of 7.2.115 or the explicit अ of 7.2.116 to इक्. "
        "The substitute class comes from 1.1.1–2; selection uses similarity "
        "(1.1.50), with the associated र्/ल् treatment for ऋ/ऌ."
    )

    @staticmethod
    def guna_of(sound: str) -> tuple[str, ...] | None:
        return IK_GUNA.get(sound)

    @staticmethod
    def vriddhi_of(sound: str) -> tuple[str, ...] | None:
        return IK_VRIDDHI.get(sound)
