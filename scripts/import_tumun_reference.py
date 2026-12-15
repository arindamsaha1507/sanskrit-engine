"""Extract तुमुन् from the Vidyut data used by Ashtadhyayi.com's कृदन्त tab."""

import json
from pathlib import Path
from urllib.request import urlopen

COMMIT = "1ad4bfdf66bf73763e4be689d37382e46288bfe4"
URL = f"https://raw.githubusercontent.com/ashtadhyayi-com/data/{COMMIT}/dhatu/dhatuforms_vidyut_shuddha_krut.txt"
PAGE_URL = "https://ashtadhyayi.com/dhatu/01.0023?tab=krut"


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


def import_reference(name: str, pratyaya: str, *, use_overrides: bool = True) -> None:
    with urlopen(URL) as response:
        forms = extract(json.load(response), pratyaya)
    data_dir = Path(__file__).resolve().parents[1] / "data"
    overrides = {}
    if use_overrides:
        overrides = json.loads(
            (data_dir / f"{name}-reference-overrides.json").read_text(encoding="utf-8")
        )
    for index, override in overrides.items():
        if forms.get(index) != override["upstream_forms"]:
            raise ValueError(
                f"Upstream forms for {index} changed; review its local override."
            )
        if override["forms"]:
            forms[index] = override["forms"]
        else:
            del forms[index]
    output = {
        "source_url": URL,
        "source_commit": COMMIT,
        "source_page": PAGE_URL,
        "source_name": "Ashtadhyayi.com कृदन्त tab (Vidyut-generated forms)",
        "pratyaya": pratyaya,
        "forms": forms,
        "overrides": overrides,
    }
    path = data_dir / f"{name}-reference.json"
    path.write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    import_reference("tumun", "तुमुन्")
