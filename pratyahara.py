"""आदिरन्त्येन सहेता (1.1.71), applied to the Māheśvara sūtras."""

from dataclasses import dataclass

# Each row records its sounds and its final इत् separately. A sound
# and an इत् can have the same spelling, e.g. ण् in different rows.
MAHESHVARA_SUTRAS = (
    (("अ", "इ", "उ"), "ण्"),
    (("ऋ", "ऌ"), "क्"),
    (("ए", "ओ"), "ङ्"),
    (("ऐ", "औ"), "च्"),
    (("ह्", "य्", "व्", "र्"), "ट्"),
    (("ल्",), "ण्"),
    (("ञ्", "म्", "ङ्", "ण्", "न्"), "म्"),
    (("झ्", "भ्"), "ञ्"),
    (("घ्", "ढ्", "ध्"), "ष्"),
    (("ज्", "ब्", "ग्", "ड्", "द्"), "श्"),
    (("ख्", "फ्", "छ्", "ठ्", "थ्", "च्", "ट्", "त्"), "व्"),
    (("क्", "प्"), "य्"),
    (("श्", "ष्", "स्"), "र्"),
    (("ह्",), "ल्"),
)


@dataclass(frozen=True)
class Expansion:
    start_row: int
    end_row: int
    sounds: tuple[str, ...]


def adir_antyena_sah_eta(start: str, end_marker: str) -> tuple[Expansion, ...]:
    """Return each positional reading, preserving sound order and repetition.

    The initial sound is included. All इत् markers are omitted. The caller
    supplies a resolved occurrence when interpreting a particular sūtra.
    """
    readings = []
    for row_index, (sounds, _) in enumerate(MAHESHVARA_SUTRAS):
        for sound_index, sound in enumerate(sounds):
            if sound != start:
                continue
            members = sounds[sound_index:]
            for end_index in range(row_index, len(MAHESHVARA_SUTRAS)):
                next_sounds, marker = MAHESHVARA_SUTRAS[end_index]
                if end_index > row_index:
                    members += next_sounds
                if marker == end_marker:
                    readings.append(Expansion(row_index + 1, end_index + 1, members))
    return tuple(readings)
