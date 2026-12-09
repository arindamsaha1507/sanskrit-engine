"""Render varṇa sequences as Devanagari text."""

from akshara.varnakaarya import get_shabda  # type: ignore[import-not-found, import-untyped]

from step import Varna


def varna_text(varna: Varna) -> str:
    sound = varna.sound.removesuffix("३")
    return (
        sound
        + ("ँ" if varna.nasalized else "")
        + ("३" if varna.sound.endswith("३") else "")
        + (varna.svara or "")
    )


def render_varnas(varnas: tuple[Varna, ...]) -> str:
    parts = []
    pending = []
    for varna in varnas:
        pending.append(varna.sound.removesuffix("३"))
        annotations = (
            ("ँ" if varna.nasalized else "")
            + ("३" if varna.sound.endswith("३") else "")
            + (varna.svara or "")
        )
        if annotations:
            # Akshara combines plain varṇas, but does not handle svara marks.
            parts.append(get_shabda(pending) + annotations)
            pending = []
    if pending:
        parts.append(get_shabda(pending))
    return "".join(parts)
