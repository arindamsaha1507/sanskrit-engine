"""Course categories and the specific derivation contexts implemented by the app."""

from dataclasses import dataclass

from dhatupatha import Dhatu
from sutras.adhyaya_03.pada_01.sutra_102 import VAH_PRAPANE, VAHYA_SENSE
from sutras.adhyaya_03.pada_01.sutra_103 import ARYA_ROOTS, ARYA_SENSES
from sutras.adhyaya_03.pada_01.varttikas_096 import VAS_NIVASE

ARTHA_SOURCE = (
    "https://docs.google.com/spreadsheets/d/e/"
    "2PACX-1vRoEiLD752eTnYHwujFjbDx2_0H9u0r7_rY4DiklXN35t7_jeJsNaNClHUp6DBC8okWmplZzX8WxHRl/"
    "pubhtml#gid=1579850680"
)

KRTYA = "कृत्याः"
FUTURE = "भविष्यत्कालनिर्देशकाः"

# Names follow the twelve numbered sections in the course index.
ARTHA_CATEGORIES = {
    KRTYA: "What is to be done or is fit to be done",
    "ण्वुलादयः": "Who performs the action",
    "अणादयः": "Who performs the action with a specified accompanying word",
    "भूतकालनिर्देशकाः": "Past action or its participants",
    "वर्तमानकालनिर्देशकाः": "Present action or its participants",
    "ताच्छीलिकाः": "Habitual action or characteristic behaviour",
    FUTURE: "Future action or its participants",
    "भावार्थकाः": "The action itself or a name for it",
    "भावार्थकाः स्त्रीलिङ्गवाचिनः": "Feminine nouns naming an action",
    "करणाधिकरणार्थकाः": "The means or place of an action",
    "खलर्थकाः": "Ease or difficulty of an action",
    "धातुसम्बन्धिनः": "The relationship between two actions",
}


@dataclass(frozen=True)
class ArthaDetail:
    label: str
    explanation: str


ARTHA_DETAILS = {
    VAHYA_SENSE: ArthaDetail(
        "करणे · Instrument of carrying",
        "Under 3.1.102, वह् takes यत् to form वह्य, a means of carrying.",
    ),
    "स्वामिन्": ArthaDetail(
        "स्वामिन् · Master",
        "Under 3.1.103, ऋ takes यत् to form अर्य in the sense of a master.",
    ),
    "वैश्य": ArthaDetail(
        "वैश्य · Vaiśya",
        "Under 3.1.103, ऋ takes यत् to form अर्य in the sense of a Vaiśya.",
    ),
    "भविष्यति": ArthaDetail(
        "Purpose of another action (क्रियायां क्रियार्थायाम्)",
        "The infinitive names the future purpose of another action. In भोक्तुं व्रजति, the person goes in order to eat (3.3.10).",
    ),
    "भावे": ArthaDetail(
        "भावे · The action itself",
        "The action is what is to be done. In त्वया एधितव्यम्, the requirement is that you thrive.",
    ),
    "कर्मणि": ArthaDetail(
        "कर्मणि · What the action acts on",
        "The form describes the action's object. माषाः पक्तव्याः means that the beans should be cooked.",
    ),
    "कर्तरि": ArthaDetail(
        "कर्तरि · Who performs the action",
        "The form describes the doer. With वस् निवासे, the vārttika gives वास्तव्य, meaning a dweller.",
    ),
    "कर्मकर्तरि": ArthaDetail(
        "कर्मकर्तरि · What undergoes the action on its own",
        "The thing acted on is presented as the subject. भिदेलिम describes wood that splits readily.",
    ),
}


def available_pratyayas(root: Dhatu | None) -> tuple[str, ...]:
    if root is None or "ganasutra" in root.tags:
        return ()
    return ("तुमुन्", "तव्य", "तव्यत्", "अनीयर्", "यत्", "केलिमर्")


def available_arthas(root: Dhatu, affix: str) -> dict[str, tuple[str, ...]]:
    if affix == "तुमुन्":
        return {FUTURE: ("भविष्यति",)}
    if affix not in {"तव्य", "तव्यत्", "अनीयर्", "यत्", "केलिमर्"}:
        return {}
    if affix == "यत्" and root.base_index in ARYA_ROOTS:
        return {KRTYA: ARYA_SENSES}
    if affix == "यत्" and root.base_index == VAH_PRAPANE:
        return {KRTYA: (VAHYA_SENSE,)}
    details: tuple[str, ...] = ("भावे",) if root.karma == "A" else ("भावे", "कर्मणि")
    if affix == "तव्यत्" and root.base_index == VAS_NIVASE:
        details += ("कर्तरि",)
    if affix == "केलिमर्" and root.karma in {"S", "D"}:
        details += ("कर्मकर्तरि",)
    return {KRTYA: details}
