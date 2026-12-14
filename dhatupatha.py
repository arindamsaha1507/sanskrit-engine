"""Read the Dhātupāṭha published by Ashtadhyayi.com."""

import json
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from unicodedata import normalize

DATA_PATH = Path(__file__).with_name("data") / "dhatupatha.json"
GANA_NAMES = {
    1: "भ्वादि",
    2: "अदादि",
    3: "जुहोत्यादि",
    4: "दिवादि",
    5: "स्वादि",
    6: "तुदादि",
    7: "रुधादि",
    8: "तनादि",
    9: "क्र्यादि",
    10: "चुरादि",
}


@dataclass(frozen=True, slots=True)
class UpasargaSense:
    name: str
    meaning_hindi: str


@dataclass(frozen=True, slots=True)
class SvaraReference:
    source_index: str
    aupadeshika: str
    source_url: str
    source_name: str = "Sanskrit Documents"


# Manually checked against the root, meaning, and gaṇa in both editions.
SVARA_REFERENCES = {
    "02.0040": SvaraReference(
        source_index="२.४०",
        aupadeshika="इ॒ण्",
        source_url=(
            "https://sanskritdocuments.org/doc_z_misc_major_works/"
            "dhatupatha_index_svara.html"
        ),
    ),
}

# Explicitly identified non-root varṇas, indexed in the source spelling.
PRONUNCIATION_ONLY = {
    "02.0007": ("चक्षिङ्", ((4, "इ"),)),
}
CITATION_ONLY = {
    "01.0925": ("छदिः", ((3, "इ"), (4, "ः"))),
    "01.1166": ("ऋति", ((2, "इ"),)),
}

# The Dhātupāṭha specifies these prefixes for these particular senses.
REQUIRED_UPASARGA_SOURCE = (
    "https://sanskritdocuments.org/doc_z_misc_major_works/dhatupathaindex.pdf#page=5"
)
REQUIRED_UPASARGAS = {
    "02.0012": "आङ्",  # आङः शासुँ इच्छायाम्
    "02.0041": "अधि",  # इङ् अध्ययने, नित्यमधिपूर्वः
    "02.0042": "अधि",  # इक् स्मरणे, अयमप्यधिपूर्वः
    "10.0368": "आङ्",  # आङः षदँ पद्यर्थे
}


@dataclass(frozen=True, slots=True)
class Dhatu:
    source_id: str
    base_index: str
    dhatu: str
    aupadeshika: str
    gana: int
    pada: str
    settva: str
    karma: str
    artha: str
    meaning_english: str
    meaning_hindi: str
    tags: tuple[str, ...]
    upasargas: tuple[UpasargaSense, ...]
    svara_reference: SvaraReference | None = None
    pronunciation_only: tuple[tuple[int, str], ...] = ()
    citation_only: tuple[tuple[int, str], ...] = ()
    antarganas: tuple[str, ...] = ()
    source_collections: tuple[str, ...] = ()

    @property
    def required_upasarga(self) -> str | None:
        return REQUIRED_UPASARGAS.get(self.base_index)


@cache
def _svara_comparison() -> dict:
    path = DATA_PATH.with_name("dhatu-svara-comparison.json")
    return json.loads(path.read_text(encoding="utf-8"))


def original_dhatu_reference(entry: Dhatu) -> SvaraReference:
    """Choose the original accent reference without changing the input spelling.

    Cards display it, and original-upadeśa conditions such as 7.2.10 consult it.
    The automatic fallback requires an exact match apart from accent marks.
    """
    if entry.svara_reference is not None:
        return entry.svara_reference
    marks = "॒॑᳚᳛"
    if not any(mark in entry.aupadeshika for mark in marks):
        comparison = _svara_comparison()
        row = comparison["entries"].get(entry.base_index)
        if row is not None:
            reference = row["vidyut"]
            unaccented = reference.translate(str.maketrans("", "", marks))
            if normalize("NFC", unaccented) == normalize("NFC", entry.aupadeshika):
                return SvaraReference(
                    entry.base_index, reference, comparison["source"], "Vidyut"
                )
    return SvaraReference(
        entry.base_index,
        entry.aupadeshika,
        "https://github.com/ashtadhyayi-com/data/blob/"
        "1ad4bfdf66bf73763e4be689d37382e46288bfe4/dhatu/data.txt",
        "Ashtadhyayi.com",
    )


def load_dhatupatha(path: Path = DATA_PATH) -> tuple[Dhatu, ...]:
    """Load the entries in source order, preserving their lexical identities."""
    with path.open(encoding="utf-8") as source:
        entries = json.load(source)["data"]
    for row in entries:
        for annotations in (PRONUNCIATION_ONLY, CITATION_ONLY):
            annotation = annotations.get(row["baseindex"])
            if annotation is not None and row["aupadeshik"] != annotation[0]:
                raise ValueError(
                    f"Source annotation for {row['baseindex']} expects "
                    f"{annotation[0]!r}, got {row['aupadeshik']!r}."
                )
    return tuple(
        Dhatu(
            source_id=row["i"],
            base_index=row["baseindex"],
            dhatu=row["dhatu"],
            aupadeshika=row["aupadeshik"],
            gana=int(row["gana"]),
            antarganas=tuple(
                name.strip()
                for name in row.get("antarganas", "").split(",")
                if name.strip()
            ),
            source_collections=tuple(
                name
                for name, present in (
                    ("सिद्धान्तकौमुदी", bool(row.get("sk_sutra"))),
                    ("लघुकौमुदी", bool(row.get("lsk_sutra"))),
                    ("पाठभेदाः", row.get("sk", "").endswith("P")),
                    ("कौमुदीबहिस्थाः", "sk" in row and not row["sk"]),
                )
                if present
            ),
            pada=row["pada"],
            settva=row["settva"],
            karma=row["karma"],
            artha=row["artha"],
            meaning_english=row["artha_english"],
            meaning_hindi=row["artha_hindi"],
            svara_reference=SVARA_REFERENCES.get(row["baseindex"]),
            pronunciation_only=(
                PRONUNCIATION_ONLY[row["baseindex"]][1]
                if row["baseindex"] in PRONUNCIATION_ONLY
                else ()
            ),
            citation_only=(
                CITATION_ONLY[row["baseindex"]][1]
                if row["baseindex"] in CITATION_ONLY
                else ()
            ),
            tags=tuple(tag.strip() for tag in row["tags"].split(",") if tag.strip()),
            upasargas=tuple(
                UpasargaSense(item["name"], item["artha_hindi"])
                for item in row["upasargas"]
            ),
        )
        for row in entries
    )


def find_dhatus(query: str) -> tuple[Dhatu, ...]:
    """Match by catalogue ID, listed dhātu, or exact aupadeśika form."""
    query = normalize("NFC", query.strip())
    index_query = query.translate(str.maketrans("०१२३४५६७८९", "0123456789"))
    return tuple(
        entry
        for entry in load_dhatupatha()
        if index_query in (entry.source_id, entry.base_index)
        or query in (normalize("NFC", entry.dhatu), normalize("NFC", entry.aupadeshika))
    )
