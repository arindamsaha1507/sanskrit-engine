"""Read the Dhātupāṭha published by Ashtadhyayi.com."""

import json
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from unicodedata import normalize

DATA_PATH = Path(__file__).with_name("data") / "dhatupatha.json"


@dataclass(frozen=True, slots=True)
class UpasargaSense:
    name: str
    meaning_hindi: str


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


@cache
def load_dhatupatha(path: Path = DATA_PATH) -> tuple[Dhatu, ...]:
    """Load the entries in source order, preserving their lexical identities."""
    with path.open(encoding="utf-8") as source:
        entries = json.load(source)["data"]
    return tuple(
        Dhatu(
            source_id=row["i"],
            base_index=row["baseindex"],
            dhatu=row["dhatu"],
            aupadeshika=row["aupadeshik"],
            gana=int(row["gana"]),
            pada=row["pada"],
            settva=row["settva"],
            karma=row["karma"],
            artha=row["artha"],
            meaning_english=row["artha_english"],
            meaning_hindi=row["artha_hindi"],
            tags=tuple(tag for tag in row["tags"].split(",") if tag),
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
