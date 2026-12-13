"""Extract तुमुन् from the Vidyut data used by Ashtadhyayi.com's कृदन्त tab."""

import json
from pathlib import Path
from urllib.request import urlopen

COMMIT = "1ad4bfdf66bf73763e4be689d37382e46288bfe4"
URL = f"https://raw.githubusercontent.com/ashtadhyayi-com/data/{COMMIT}/dhatu/dhatuforms_vidyut_shuddha_krut.txt"
PAGE_URL = "https://ashtadhyayi.com/dhatu/01.0023?tab=krut"


def extract(source: dict) -> dict[str, list[str]]:
    return {
        index: list(
            dict.fromkeys(
                form.strip()
                for variant in record["तुमुन्"].split(";")
                for form in variant.split(",", 1)[0].split("/")
                if form.strip()
            )
        )
        for index, record in source.items()
        if record.get("तुमुन्")
    }


if __name__ == "__main__":
    with urlopen(URL) as response:
        forms = extract(json.load(response))
    data_dir = Path(__file__).resolve().parents[1] / "data"
    overrides = json.loads(
        (data_dir / "tumun-reference-overrides.json").read_text(encoding="utf-8")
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
        "pratyaya": "तुमुन्",
        "forms": forms,
        "overrides": overrides,
    }
    path = Path(__file__).resolve().parents[1] / "data" / "tumun-reference.json"
    path.write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
