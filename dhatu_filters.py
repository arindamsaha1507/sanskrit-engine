"""Facets for the searchable Dhātupāṭha selector."""

from dataclasses import replace
from functools import cache

from dhatupatha import GANA_NAMES, Dhatu
from pratyahara import adir_antyena_sah_eta
from step import DerivationState, Designation
from sutras.adhyaya_01.pada_03.sutra_002 import VOWELS, UpadesheAjanunasikaIt
from sutras.adhyaya_01.pada_03.sutra_003 import Halantyam
from sutras.adhyaya_01.pada_03.sutra_005 import AdirNitudavah
from sutras.adhyaya_01.pada_03.varttika_ir_it import IrItSanjnaVachya

PADA = {"P": "परस्मैपदम्", "A": "आत्मनेपदम्", "U": "उभयपदम्"}
SETTVA = {"S": "सेट्", "A": "अनिट्", "V": "वेट्"}
KARMA = {"S": "सकर्मकः", "A": "अकर्मकः", "D": "द्विकर्मकः"}

BASIC_FILTERS = {
    "gana": "गणः · Gaṇa",
    "antargana": "अन्तर्गणः · Subgroup",
    "pada": "पदम् · Pada",
    "settva": "इडागमः · Iṭ augment",
    "karma": "कर्म · Transitivity",
}
ADVANCED_FILTERS = {
    "vowel_count": "अचां सङ्ख्या · Vowel count",
    "initial": "आदिवर्णः · Initial sound",
    "final": "अन्त्यवर्णः · Final sound",
    "upadha": "उपधावर्णः · Penultimate sound",
    "upadesha": "उपदेशः · Taught initial",
    "svara": "स्वरभेदः · Accent class",
    "anubandha": "अनुबन्धः · It marker",
    "sanadi": "स्वार्थिकप्रत्ययः · Svārthika affix",
    "collection": "ग्रन्थः · Source collection",
    "category": "विशेषः · Entry category",
}

_SHORT_VOWEL = dict(zip("आईऊॠॡ", "अइउऋऌ"))
_JHAL = frozenset(adir_antyena_sah_eta("झ्", "ल्")[0].sounds)
_RAL = frozenset(adir_antyena_sah_eta("र्", "ल्")[0].sounds)
_ECH = frozenset("एओऐऔ")
_NASALS = {"ङ्", "ञ्", "ण्", "न्", "म्"}
_SINGLE_MARKERS = (UpadesheAjanunasikaIt(), Halantyam())
_GROUP_MARKERS = {("ञ्", "इ"): "ञीत्", ("ट्", "उ"): "ट्वित्", ("ड्", "उ"): "ड्वित्"}
_CATEGORIES = {
    "ganasutra": "गणसूत्राणि",
    "common": "प्रसिद्धधातवः",
    "छान्दसः": "छान्दसधातवः",
    "सौत्रः": "सौत्रधातवः",
}


def _sounds(form: str) -> DerivationState | None:
    try:
        return DerivationState.from_forms(form)
    except ValueError:
        # A missing or unparsable spelling can still match lexical filters.
        return None


def _sound_name(sound: str, suffix: str) -> str:
    if sound == "र्":
        return "रेफ" + suffix
    return sound.removesuffix("्") + "कार" + suffix


def _teaching_facets(entry: Dhatu) -> tuple[tuple[str, ...], tuple[str, ...]]:
    try:
        state = DerivationState.from_forms(entry)
    except ValueError:
        return (), ()
    group = state.groups[0]
    state = replace(
        state,
        designations=(*state.designations, Designation(group.ref, "धातु", "1.3.1")),
    )
    varnas = {v.ref: v.sound.removesuffix("३") for v in state.varnas}
    excluded = {
        fact.bearer
        for fact in state.designations
        if fact.name in {"उच्चारणार्थ", "निर्देशार्थ"}
    }
    initial_markers = AdirNitudavah().find_targets(state)
    tags = [
        _GROUP_MARKERS[(varnas[first], varnas[second])]
        for first, second in initial_markers
    ]
    if IrItSanjnaVachya().find_targets(state):
        tags.append("इरित्")
    for rule in _SINGLE_MARKERS:
        for (ref,) in rule.find_targets(state):
            if ref in excluded:
                continue
            sound = varnas[ref]
            tags.append(
                sound + "दित्" if sound in VOWELS else sound.removesuffix("्") + "ित्"
            )
            if _SHORT_VOWEL.get(sound, sound) in {"उ", "ऋ", "ऌ"}:
                tags.append("उगित्")
    if "मित्" in entry.tags:
        tags.append("मित्")
    start = next(
        (
            varnas[ref]
            for ref in group.members
            if ref not in (initial_markers[0] if initial_markers else ())
        ),
        "",
    )
    upadesha = {"ष्": ("षोपदेशः",), "ण्": ("णोपदेशः",)}.get(start, ())
    return upadesha, tuple(tags)


@cache
def _facets(entry: Dhatu) -> dict[str, tuple[str, ...]]:
    values = {
        "gana": (GANA_NAMES[entry.gana],),
        "antargana": entry.antarganas,
        "category": tuple(
            label for marker, label in _CATEGORIES.items() if marker in entry.tags
        ),
    }
    if "ganasutra" in entry.tags:
        return values

    for field, labels in (("pada", PADA), ("settva", SETTVA), ("karma", KARMA)):
        if label := labels.get(getattr(entry, field)):
            values[field] = (label,)
    values["svara"] = tuple(
        tag for tag in entry.tags if tag in {"उदात्तोपदेशः", "अनुदात्तोपदेशः"}
    )
    values["sanadi"] = tuple(
        "नित्यं णिच्" if tag == "नित्यणिच्" else tag
        for tag in entry.tags
        if tag in {"सन्", "नित्यणिच्", "णिज्विकल्पः", "आय", "ईयङ्", "णिङ्"}
    )
    values["collection"] = entry.source_collections
    values["upadesha"], values["anubandha"] = _teaching_facets(entry)

    listed = _sounds(entry.dhatu)
    if listed is None:
        return values
    sounds = tuple(v.sound.removesuffix("३") for v in listed.varnas)
    initial, final = sounds[0], sounds[-1]
    vowels = sum(sound in VOWELS for sound in sounds)
    values["vowel_count"] = ("एकाच्" if vowels == 1 else "अनेकाच्",) if vowels else ()
    values["initial"] = (
        _sound_name(initial, "ादिः"),
        "अजादिः" if initial in VOWELS else "हलादिः",
        *(
            label
            for includes, label in (
                (initial in VOWELS and initial not in {"अ", "आ"}, "इजादिः"),
                (initial in _JHAL, "झलादिः"),
            )
            if includes
        ),
    )
    values["final"] = (
        _sound_name(final, "ान्तः"),
        "अजन्तः" if final in VOWELS else "हलन्तः",
        *(
            label
            for includes, label in (
                (final in VOWELS and final not in {"अ", "आ"}, "इजन्तः"),
                (final in _ECH, "एजन्तः"),
                (final in _JHAL, "झलन्तः"),
                (final in _RAL, "रलन्तः"),
                (final in _NASALS, "अनुनासिकान्तः"),
            )
            if includes
        ),
    )
    if len(sounds) > 1:
        values["upadha"] = (_sound_name(sounds[-2], "ोपधः"),)
    return values


@cache
def filter_options(roots: tuple[Dhatu, ...]) -> dict[str, tuple[str, ...]]:
    options: dict[str, set[str]] = {
        key: set() for key in (*BASIC_FILTERS, *ADVANCED_FILTERS)
    }
    for entry in roots:
        for facet, values in _facets(entry).items():
            options[facet].update(values)
    ordered = {key: tuple(sorted(values)) for key, values in options.items()}
    for key, labels in (
        ("gana", GANA_NAMES),
        ("pada", PADA),
        ("settva", SETTVA),
        ("karma", KARMA),
    ):
        ordered[key] = tuple(
            label for label in labels.values() if label in options[key]
        )
    return ordered


def filter_dhatus(
    roots: tuple[Dhatu, ...], selected: dict[str, list[str]], excluded: list[str]
) -> tuple[Dhatu, ...]:
    """Match any value in each active facet, then intersect the facets."""
    active = [
        (key, set(values), key in excluded)
        for key, values in selected.items()
        if values
    ]
    if not active:
        return roots
    return tuple(
        entry
        for entry in roots
        if all(
            bool(values.intersection(_facets(entry).get(key, ()))) != negate
            for key, values, negate in active
        )
    )
