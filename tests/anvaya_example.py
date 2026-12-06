"""First round of the अन्वय prakriyā. Run with Python 3.10 or newer."""

from argparse import ArgumentParser
from dataclasses import dataclass
from unicodedata import normalize

from dhatupatha import find_dhatus


@dataclass(frozen=True)
class ExampleStep:
    sutra: str
    form: str
    reason: str


def dhatupatha(entry):
    """Resolve input spellings to Ashtadhyayi.com's Dhātupāṭha 02.0040."""
    if normalize("NFC", entry) in {"इण्", "इणँ", "02.0040", "०२.००४०"}:
        return find_dhatus("02.0040")[0].aupadeshika
    raise ValueError(f"Dhātupāṭha entry outside current coverage: {entry}")


def bhuvadayo_dhatavah(root):
    return ExampleStep("1.3.1", root, "Assign धातु to Dhātupāṭha entry 02.0040 (गतौ).")


def halantyam(upadesha):
    # In the two upadeśa forms supported here, the last consonant has a virāma.
    return upadesha[-2:] if upadesha.endswith("्") else ""


def tasya_lopah(upadesha, marker):
    return upadesha.removesuffix(marker)


def upasargah_kriyayoge(prefix, root):
    return ExampleStep(
        "1.4.59",
        f"{prefix} | {root}",
        "अनु is in प्रादिगण and qualifies as an उपसर्ग in connection with this action.",
    )


def te_prag_dhatoh(prefix, root):
    return ExampleStep(
        "1.4.80", f"{prefix} + {root}", "Place the उपसर्ग before the धातु."
    )


def er_ac(root, sense):
    return sense == "भावार्थ" and root.endswith(("इ", "ई"))


def nandigrahi_pacadibhyo(prefix, root, sense):
    # The worked article documents this pair in the agent sense.
    return sense == "कर्त्रर्थ" and (prefix, root) == ("अनु", "इ")


def ardhadhatukam_shesah(is_dhatu_suffix, is_tin, is_shit):
    return is_dhatu_suffix and not (is_tin or is_shit)


def sarvadhatukardhadhatukayoh(vowel, *, ardhadhatuka):
    # Only the vowels needed for this first derivation are represented.
    return {"इ": "ए", "ई": "ए"}.get(vowel) if ardhadhatuka else None


def iko_yan_aci(vowel, following):
    if following in {"अ", "इ", "ए"}:
        return {"इ": "य्", "उ": "व्"}.get(vowel)
    return None


def echo_yavayavah(vowel, following):
    if vowel == "ए" and following == "अ":
        return "अय्"
    return None


def krt_taddhita_samasas_ca(form, *, krt):
    if krt:
        return ExampleStep(
            "1.2.46", form, "Designate the completed कृत् derivative as प्रातिपदिक."
        )
    raise ValueError("No supported basis for प्रातिपदिक designation.")


def derive(prefix, root_input, sense, suffix=None):
    """Derive one supported sense, validating an explicitly supplied suffix."""
    root = dhatupatha(root_input)
    if prefix != "अनु" or suffix not in {None, "अच्"}:
        raise ValueError("This round covers अनु with Dhātupāṭha 02.0040 and अच्.")

    steps = [bhuvadayo_dhatavah(root)]
    marker = halantyam(root)
    steps.append(ExampleStep("1.3.3", root, f"Mark {marker} as इत् in the धातु."))
    root = tasya_lopah(root, marker)
    steps.append(ExampleStep("1.3.9", root, f"Hide {marker} from the visible form."))
    steps.extend((upasargah_kriyayoge(prefix, root), te_prag_dhatoh(prefix, root)))

    if er_ac(root, sense):
        licensing_rule = "3.3.56"
        reason = "The धातु ends in इ and the requested sense is भावार्थ."
    elif nandigrahi_pacadibhyo(prefix, root, sense):
        licensing_rule = "3.1.134"
        reason = (
            "The worked अन्वय derivation licenses अच् for this prefixed root in कर्त्रर्थ."
        )
    else:
        raise ValueError(f"Sense outside current coverage: {sense}")

    supplied = suffix is not None
    suffix = "अच्"
    stem = f"{prefix} + {root}"
    form = f"{stem} + {suffix}"
    action = "Validate the supplied अच्." if supplied else "Select अच्."
    steps.append(ExampleStep(licensing_rule, form, f"{action} {reason}"))
    steps.append(
        ExampleStep("3.1.1, 3.1.2", form, "अच् is a प्रत्यय placed after the धातु.")
    )
    steps.append(
        ExampleStep("3.1.91, 3.1.93", form, "अच् is a कृत् प्रत्यय in the scope of धातोः.")
    )
    marker = halantyam(suffix)
    steps.append(ExampleStep("1.3.3", form, f"Mark {marker} as इत् in the प्रत्यय."))
    suffix_surface = tasya_lopah(suffix, marker)
    form = f"{stem} + {suffix_surface}"
    steps.append(ExampleStep("1.3.9", form, f"Hide {marker} from the visible form."))
    ardhadhatuka = ardhadhatukam_shesah(
        is_dhatu_suffix=True, is_tin=False, is_shit=marker == "श्"
    )
    steps.append(
        ExampleStep(
            "3.4.114",
            form,
            "अच् is a धातु suffix outside the तिङ् and शित् classes, so it is आर्धधातुक.",
        )
    )
    steps.append(ExampleStep("1.4.13", form, "इ is the अङ्ग for this suffix."))

    guna = sarvadhatukardhadhatukayoh(root, ardhadhatuka=ardhadhatuka)
    if guna and iko_yan_aci("उ", root):
        steps.append(
            ExampleStep(
                "परिभाषा 50",
                form,
                "अन्तरङ्गत्वम् gives root–suffix गुण priority over 6.1.77 at अनु | इ.",
            )
        )
    if guna and iko_yan_aci(root, suffix_surface):
        steps.append(
            ExampleStep(
                "1.4.2",
                form,
                "At इ | अ, 7.3.84 and 6.1.77 both replace इ. विप्रतिषेधम् selects the later rule, 7.3.84.",
            )
        )
    steps.append(
        ExampleStep(
            "7.3.84",
            f"{prefix} + {guna} + {suffix_surface}",
            "Replace इ with its गुण, ए.",
        )
    )

    # Render the newly adjacent न् and व् as a Devanagari consonant cluster.
    prefix_parts = "अन्" + iko_yan_aci("उ", guna)
    steps.append(
        ExampleStep(
            "6.1.77",
            f"{prefix_parts} + {guna} + {suffix_surface}",
            "Replace the final उ of अनु with व् before ए.",
        )
    )
    root_parts = echo_yavayavah(guna, suffix_surface)
    steps.append(
        ExampleStep(
            "6.1.78",
            f"{prefix_parts} + {root_parts} + {suffix_surface}",
            "Replace ए with अय् before अ. The two sandhi operations can also run in reverse order here.",
        )
    )
    # Both following अ sounds are written as inherent vowels.
    result = prefix_parts.removesuffix("्") + root_parts.removeprefix("अ").removesuffix(
        "्"
    )
    steps.append(krt_taddhita_samasas_ca(result, krt=True))
    return steps


SENSES = {
    "भावार्थ": "भावार्थ",
    "bhaavaartha": "भावार्थ",
    "action": "भावार्थ",
    "कर्त्रर्थ": "कर्त्रर्थ",
    "agent": "कर्त्रर्थ",
    "doer": "कर्त्रर्थ",
}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("expression", nargs="?", help="Example: अनु + इणँ + भावार्थ")
    parser.add_argument("--concise", action="store_true")
    args = parser.parse_args()
    try:
        expression = (
            args.expression
            if args.expression is not None
            else input("Enter a root or derivation request: ")
        )
        parts = [part.strip() for part in expression.split("+")]
        roots = [part for part in parts if part in {"इण्", "इणँ", "02.0040", "०२.००४०"}]
        prefixes = [part for part in parts if part == "अनु"]
        suffixes = [part for part in parts if part == "अच्"]
        senses = [
            SENSES[part.casefold()] for part in parts if part.casefold() in SENSES
        ]
        if len(roots) != 1 or any(
            len(group) > 1 for group in (prefixes, suffixes, senses)
        ):
            raise ValueError(
                "Supply one supported root and at most one prefix, suffix, and sense."
            )
        if len(parts) != sum(map(len, (roots, prefixes, suffixes, senses))):
            raise ValueError("One or more parts are outside current coverage.")
        if not senses and not suffixes:
            goal = input(
                "What do you want to form? action noun [1], doer noun [2], verb [3]: "
            ).strip()
            if goal in {"3", "verb"}:
                raise ValueError("Verb forms are outside current coverage.")
            selected = {"1": "भावार्थ", "2": "कर्त्रर्थ"}.get(
                goal, SENSES.get(goal.casefold())
            )
            if selected is None:
                raise ValueError("Choose action noun, doer noun, or verb.")
            senses = [selected]
        prefix = (
            prefixes[0]
            if prefixes
            else input("Which उपसर्ग? This round supports अनु: ").strip()
        )
        for sense in senses or ["भावार्थ", "कर्त्रर्थ"]:
            steps = derive(prefix, roots[0], sense, next(iter(suffixes), None))
            print(f"\n{sense} · {steps[-1].form}")
            if not args.concise:
                print(f"Input {roots[0]} → Dhātupāṭha 02.0040 {dhatupatha(roots[0])}")
                reference = find_dhatus("02.0040")[0].svara_reference
                if reference is not None:
                    print(
                        f"Svara reference (Sanskrit Documents {reference.source_index}): "
                        f"{reference.aupadeshika}"
                    )
            for step in steps:
                detail = f"  {step.reason}" if not args.concise else ""
                print(f"{step.sutra:>16}  {step.form}{detail}")
    except (ValueError, EOFError) as error:
        parser.exit(2, f"{error or 'Input ended before the request was complete.'}\n")


if __name__ == "__main__":
    main()
