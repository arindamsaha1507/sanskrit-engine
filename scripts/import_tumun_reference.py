"""Extract the तुमुन् column from the pinned Ashtadhyayi.com reference data."""

import json
from pathlib import Path
from urllib.request import urlopen

COMMIT = "1ad4bfdf66bf73763e4be689d37382e46288bfe4"
URL = f"https://raw.githubusercontent.com/ashtadhyayi-com/data/{COMMIT}/dhatu/dhatuforms_krut.txt"


def extract(source: dict) -> dict[str, list[str]]:
    return {
        index: list(
            dict.fromkeys(
                form.strip() for form in record["तुमुन्"].split(",") if form.strip()
            )
        )
        for index, record in source.items()
        if record.get("तुमुन्")
    }


if __name__ == "__main__":
    with urlopen(URL) as response:
        forms = extract(json.load(response))
    output = {
        "source_url": URL,
        "source_commit": COMMIT,
        "pratyaya": "तुमुन्",
        "forms": forms,
    }
    path = Path(__file__).resolve().parents[1] / "data" / "tumun-reference.json"
    path.write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
