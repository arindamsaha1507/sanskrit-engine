# Sanskrit Vyutpatti

A work-in-progress Sanskrit derivation engine with a simple Streamlit interface
for exploring Dhātupāṭha entries and rule traces.

## Run the app

With [uv](https://docs.astral.sh/uv/) installed:

```sh
uv sync
uv run streamlit run app.py
```

Search the dhātu list by its displayed index, form, or meaning, select an entry,
and choose **Run derivation**. The result shows the combined visible form, the
uncollapsed prakriyā with rule text, explanations, successive states, and
any recorded blocks or unresolved conflicts. The **Audit** tab runs every
dhātu through the installed rules and lists the entries whose derived form
differs from the listed dhātu.

Derivation elements appear as cards with coloured saṃjñā tags. Whole-element
designations stay on the card; sound-specific designations appear beside the
affected varṇa. A vertical chain shows each state once, joined by its applied
sūtra and
explanation. Resulting cards mark newly assigned tags and retain hidden
sounds with a strike-through and a lopa label. Rule-backed tags open their
notes in a new tab. The card renderer supports dhātus, pratyayas, and other
groups in the engine state; the app's input remains a single Dhātupāṭha entry.

The engine currently implements sūtras 1.1.46–47, 1.1.65, 1.2.27, 1.3.1–1.3.9,
6.1.64–65, 6.1.73, 6.1.75, 7.1.58, 8.2.1, 8.2.78, 8.3.24, 8.4.40–41, 8.4.53,
8.4.58,
and an इर्-इत् vārttika.
“Settled” means those installed rules have no further changes to make; it does
not mean a complete word has been derived. The separate worked अन्वय example
is not run by this app.

For 6.1.64, the engine infers and reverses initial-ष्-conditioned णत्व in a
root's taught spelling when permitted intervening sounds are present. This
does not model 8.4.2 as a general forward rule.

See [data/README.md](data/README.md) for the Dhātupāṭha source and svara
comparison.

## Audit aupadeśika-to-dhātu reduction

Run the catalogue-wide diagnostic with:

```sh
uv run python -m unittest -v tests.test_dhatu_derivation
```

It uses the same resolver as the app to apply the registered sūtras and
vārttika, then compares each resulting visible form with its listed `dhatu`.
The full-catalogue test intentionally fails while mismatches remain; its
failure message reports the count and representative entries. Gaṇasūtra
catalogue records are excluded because they are not individual dhātus.

The current mismatches are recorded in
[data/audit-mismatches.json](data/audit-mismatches.json). A test fails when the
record is stale, so refresh it after changing the rules:

```sh
uv run python -m audit
```

## Browse sutras

The **Sutras** tab lists the full Aṣṭādhyāyī catalogue. Search by Devanagari
text or sūtra number, filter by adhyāya and pāda, or show only entries with
explanations. **Read explanation** opens the app's existing rule notes and a
source explanation link. References such as `?sutra=1.3.2` open these notes
directly. The catalogue is bundled locally; browsing does not need a network
connection (external source links do).
