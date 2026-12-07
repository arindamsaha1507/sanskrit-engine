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
uncollapsed prakriyā with rule text, explanations, before-and-after forms, and
any recorded blocks or unresolved conflicts.

The engine currently implements sūtras 1.3.1–1.3.9 and an इर्-इत् vārttika.
“Settled” means those installed rules have no further changes to make; it does
not mean a complete word has been derived. The separate worked अन्वय example
is not run by this app.

See [data/README.md](data/README.md) for the Dhātupāṭha source and svara
comparison.
