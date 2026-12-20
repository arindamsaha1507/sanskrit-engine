"""Import कृदन्त reference forms from the Vidyut export used by Ashtadhyayi.com."""

import json
from pathlib import Path
from urllib.request import urlopen

COMMIT = "1ad4bfdf66bf73763e4be689d37382e46288bfe4"
URL = f"https://raw.githubusercontent.com/ashtadhyayi-com/data/{COMMIT}/dhatu/dhatuforms_vidyut_shuddha_krut.txt"
PAGE_URL = "https://ashtadhyayi.com/dhatu/01.0023?tab=krut"
DATA_DIR = Path(__file__).resolve().parents[1] / "data"

REQUIRED_REVIEWS = {
    "01.0114": "ष्वक्कँ (सत्व-प्रतिषेध and any resulting णत्व)",
    "02.0007": "चक्षिङ् (आर्धधातुक substitutions and their conditions)",
    "06.0174": "फुल् (कुटादि membership and its effect on गुण)",
}


def extract(source: dict, pratyaya: str = "तुमुन्") -> dict[str, list[str]]:
    return {
        index: list(
            dict.fromkeys(
                form.strip()
                for variant in record[pratyaya].split(";")
                for form in variant.split(",", 1)[0].split("/")
                if form.strip()
            )
        )
        for index, record in source.items()
        if record.get(pratyaya)
    }


def import_reference(name: str, pratyaya: str, *, source_page: str = PAGE_URL) -> None:
    with urlopen(URL) as response:
        forms = extract(json.load(response), pratyaya)
    override_path = DATA_DIR / f"{name}-reference-overrides.json"
    overrides = (
        json.loads(override_path.read_text(encoding="utf-8"))
        if override_path.exists()
        else {}
    )
    missing_reviews = [
        f"{index} {reason}: {', '.join(forms[index])}"
        for index, reason in REQUIRED_REVIEWS.items()
        if forms.get(index) and index not in overrides
    ]
    if missing_reviews:
        raise ValueError(
            f"Review the following {pratyaya} references in {override_path.name}\n"
            + "\n".join(missing_reviews)
        )
    for index, override in overrides.items():
        if forms.get(index) != override["upstream_forms"]:
            raise ValueError(
                f"Upstream {pratyaya} forms for {index} changed in "
                f"{override_path.name}. Review {forms.get(index)!r}."
            )
        if (
            not override.get("note", "").strip()
            or not override.get("source_url", "").strip()
        ):
            raise ValueError(
                f"Add a note and source for {index} in {override_path.name}."
            )
        if override["forms"]:
            forms[index] = override["forms"]
        else:
            del forms[index]
    output = {
        "source_url": URL,
        "source_commit": COMMIT,
        "source_page": source_page,
        "source_name": "Ashtadhyayi.com कृदन्त tab (Vidyut-generated forms)",
        "pratyaya": pratyaya,
        "forms": forms,
        "overrides": overrides,
    }
    path = DATA_DIR / f"{name}-reference.json"
    path.write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    import_reference("tumun", "तुमुन्")
