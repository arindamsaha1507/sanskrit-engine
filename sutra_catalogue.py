"""Offline Aṣṭādhyāyī catalogue, separate from the installed engine rules."""

import json
from dataclasses import dataclass
from functools import cache
from pathlib import Path


@dataclass(frozen=True, slots=True)
class SlideReference:
    lecture: int
    slide: int
    file_id: str
    topic: str

    @property
    def label(self) -> str:
        return (
            f"Neelesh Bodas · Lecture {self.lecture}, slide {self.slide} · {self.topic}"
        )

    @property
    def url(self) -> str:
        return f"https://drive.google.com/file/d/{self.file_id}/view#page={self.slide}"


# Verified pages in Bodas's कृदन्तप्रकरणम् course. These are teaching references.
_PRECEDENCE = "1To5O0clajUWFXLtSjEA86BDKJHjMuVCc"
_GRADE = "1UAibFa9vyXsfCHQspiCK4tmpdZbELRAb"
_ATIDESHA = "1nG4akh3rLv5hd55ePQvgFLg1Hh_McbV9"
_ARDHADHATUKA = "11lcR4kyT0vXxCmQKkaGZrSz8PY0McagK"

TEACHING_SLIDES = {
    "1.1.5": (SlideReference(21, 7, _GRADE, "गुणवृद्धिप्रतिषेध"),),
    "1.1.57": (
        SlideReference(
            27, 8, "1atdeb4I_x2pyKkV4BckOAeTSf7ebJ-Eg", "स्थानिवद्भाव after अतो लोपः"
        ),
    ),
    "1.2.1": (SlideReference(33, 10, _ATIDESHA, "कुटादि अतिदेश with तव्य"),),
    "1.2.2": (SlideReference(33, 12, _ATIDESHA, "ङित् treatment after विज्"),),
    "1.4.2": (SlideReference(12, 13, _PRECEDENCE, "विप्रतिषेध"),),
    "2.4.35": (
        SlideReference(11, 8, _ARDHADHATUKA, "आर्धधातुकविवक्षा and suffix selection"),
    ),
    "2.4.52": (SlideReference(11, 12, _ARDHADHATUKA, "अस् → भू"),),
    "2.4.53": (SlideReference(11, 13, _ARDHADHATUKA, "ब्रू → वच्"),),
    "2.4.54": (SlideReference(11, 14, _ARDHADHATUKA, "चक्षिङ् → ख्याञ्"),),
    "6.1.77": (SlideReference(12, 6, _PRECEDENCE, "यण् as a competing operation"),),
    "6.4.77": (
        SlideReference(21, 9, _GRADE, "इयङ् and उवङ्"),
        SlideReference(12, 8, _PRECEDENCE, "General अपवाद principle (परिभाषा 58)"),
    ),
    "7.2.35": (
        SlideReference(16, 7, "15n-1nxAnL2wiQab3iMTc3M4Zp-5tq_CO", "When इट् is added"),
    ),
    "8.2.1": (SlideReference(12, 14, _PRECEDENCE, "पूर्वत्रासिद्धम्"),),
}


@dataclass(frozen=True, slots=True)
class SutraEntry:
    chapter: int
    quarter: int
    number: int
    text: str

    @property
    def sutra_id(self) -> str:
        return f"{self.chapter}.{self.quarter}.{self.number}"


@cache
def load_sutras() -> tuple[SutraEntry, ...]:
    path = Path(__file__).parent / "data" / "sutras.json"
    records = json.loads(path.read_text(encoding="utf-8"))
    return tuple(SutraEntry(**record) for record in records)


def filter_sutras(
    entries: tuple[SutraEntry, ...],
    query: str = "",
    chapter: int | None = None,
    quarter: int | None = None,
) -> tuple[SutraEntry, ...]:
    # Accept both Latin and Devanagari digits in references.
    query = query.strip().translate(str.maketrans("०१२३४५६७८९", "0123456789"))
    parts = query.split(".")
    exact_reference = len(parts) == 3 and all(part.isdigit() for part in parts)
    return tuple(
        entry
        for entry in entries
        if (chapter is None or entry.chapter == chapter)
        and (quarter is None or entry.quarter == quarter)
        and (
            entry.sutra_id == query
            if exact_reference
            else not query or entry.sutra_id.startswith(query) or query in entry.text
        )
    )
