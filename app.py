"""Explore the current derivation engine with a Dhātupāṭha entry."""

from base64 import b64encode
from functools import cache
from pathlib import Path

import streamlit as st

from audit import DhatuAudit, audit_dhatupatha
from cards import state_cards
from dhatupatha import Dhatu, load_dhatupatha
from render import render_varnas, varna_text
from resolver import DerivationResult, StopReason, derive
from step import DerivationState, ElementRef, RuleExplanation
from sutra import SupportingSutra
from sutra_catalogue import filter_sutras, load_sutras
from sutras import SOURCE_RULES, SUTRAS, VARTTIKAS
from sutras.adhyaya_03.pada_03.sutra_010 import TumunnvulauKriyayamKriyarthayam


@cache
def app_styles() -> str:
    assets = Path(__file__).parent / "assets"
    font = b64encode((assets / "NotoSerifDevanagari.woff2").read_bytes()).decode(
        "ascii"
    )
    return (
        '<style>@font-face { font-family: "Noto Serif Devanagari"; '
        f'src: url(data:font/woff2;base64,{font}) format("woff2"); '
        "font-weight: 100 900; font-display: swap; }"
        + (assets / "app.css").read_text(encoding="utf-8")
        + "</style>"
    )


def visible_text(state: DerivationState) -> str:
    return render_varnas(state.visible_varnas()) or "—"


def target_text(state: DerivationState, targets: tuple[ElementRef, ...]) -> str:
    varnas = {varna.ref: varna for varna in state.varnas}
    groups = {group.ref: group.original_form for group in state.groups}
    if all(target in varnas for target in targets):
        return render_varnas(tuple(varnas[target] for target in targets))
    return ", ".join(
        varna_text(varnas[target])
        if target in varnas
        else groups.get(target, f"element {target.id}")
        for target in targets
    )


def show_rule_explanation(detail: RuleExplanation) -> None:
    rule = SUTRAS.get(detail.sutra)
    title = detail.sutra
    if rule and rule.text:
        title += f" · {rule.text}"
    if rule and rule.source_url:
        title = f"[{title}]({rule.source_url})"
    st.markdown(f"**{title}**")
    if isinstance(rule, SupportingSutra):
        st.write(rule.description)
    st.write(detail.reason)


def show_result(root: Dhatu, result: DerivationResult) -> None:
    st.subheader(f"Derivation: {root.aupadeshika}")
    st.caption(f"Dhātupāṭha {root.base_index} · {root.artha}")

    st.caption("Combined visible form")
    st.write(visible_text(result.state))
    st.caption("A settled result does not necessarily represent a complete derivation.")

    if result.stop_reason is StopReason.SETTLED:
        st.success("Settled: no further changes from the currently installed rules.")
    elif result.stop_reason is StopReason.UNRESOLVED:
        st.warning("Unresolved: the engine needs a rule-precedence decision.")
    else:
        st.error("Cycle detected: the engine returned to a previous state.")

    st.subheader("Prakriyā · rule trace")
    st.caption(
        "Follow the cards from top to bottom; each sūtra connects one state to the next. "
        "New tags mark assigned saṃjñās. Crossed-out sounds have undergone lopa. "
        "Select a linked saṃjñā tag to open its rule notes in a new tab."
    )
    st.html(
        '<div class="sv-legend" aria-label="Saṃjñā colour guide">'
        '<span class="sv-tag sv-tag--root">धातु</span>'
        '<span class="sv-tag sv-tag--affix">प्रत्यय · विभक्ति · तद्धित</span>'
        '<span class="sv-tag sv-tag--marker">इत्</span>'
        '<span class="sv-tag sv-tag--source">उपदेश</span>'
        "<span>Tags belong to the element or sound beside them.</span></div>"
    )
    if not result.steps:
        st.info("No state-changing rule was applied.")
    st.caption("Initial state" if result.steps else "Current state")
    st.html(state_cards(result.steps[0].before if result.steps else result.state))
    for number, step in enumerate(result.steps, start=1):
        with st.container(key=f"sutra-link-{number}"):
            rule = (
                SUTRAS.get(step.sutra)
                or VARTTIKAS.get(step.sutra)
                or SOURCE_RULES.get(step.sutra)
            )
            heading = f"{number}. {step.sutra}"
            if rule and rule.text:
                heading += f" · {rule.text}"
            if step.sutra in SUTRAS:
                st.markdown(f"**[{heading}](?sutra={step.sutra})**")
            else:
                st.markdown(f"**{heading}**")
            st.caption(f"Target: {target_text(step.before, step.targets)}")
            st.write(step.reason)
            if step.supporting_sutras:
                st.caption(f"Supporting rules: {', '.join(step.supporting_sutras)}")
            if step.rule_explanations:
                with st.expander("Rule details"):
                    for detail in step.rule_explanations:
                        show_rule_explanation(detail)
        st.html(state_cards(step.after, previous=step.before, targets=step.targets))

    blocks = [decision for round_ in result.rounds for decision in round_.blocks]
    if blocks:
        st.subheader("Blocked applications")
        for decision in blocks:
            st.write(
                f"{decision.blocker.sutra} blocked {decision.candidate.sutra}"
                f" on {target_text(decision.candidate.before, decision.candidate.targets)}."
            )
            if decision.explanation:
                with st.expander("Precedence details"):
                    show_rule_explanation(decision.explanation)

    conflicts = [conflict for round_ in result.rounds for conflict in round_.conflicts]
    if conflicts:
        st.subheader("Unresolved conflicts")
        for conflict in conflicts:
            st.write(conflict.reason)
            for application in conflict.applications:
                st.write(
                    f"{application.sutra} · "
                    f"{target_text(application.before, application.targets)}"
                )


@st.cache_resource(show_spinner="Deriving every dhātu…")
def cached_audit() -> DhatuAudit:
    return audit_dhatupatha()


def show_audit() -> None:
    audit = cached_audit()
    mismatched = len(audit.mismatches)
    st.write(
        "Each dhātu's aupadeśika form is run through the root-preparation rules, then "
        "compared with its listed dhātu form. Many mismatches are expected "
        "until more sūtras are implemented. Pratyaya introduction is excluded "
        "from this root-form audit."
    )
    checked, matched, failed, excluded = st.columns(4)
    checked.metric("Checked", audit.checked)
    matched.metric("Matching", audit.checked - mismatched)
    failed.metric("Mismatching", mismatched)
    excluded.metric("Gaṇasūtras excluded", len(audit.excluded_records))

    if not mismatched:
        st.info("No mismatches under the installed rules and source annotations.")
        return

    by_gana: dict[int, int] = {}
    for mismatch in audit.mismatches:
        by_gana[mismatch.entry.gana] = by_gana.get(mismatch.entry.gana, 0) + 1
    st.subheader("Mismatches by gaṇa")
    st.bar_chart({"Mismatches": dict(sorted(by_gana.items()))})

    st.subheader("Mismatching entries")
    ganas = st.multiselect(
        "Filter by gaṇa",
        sorted(by_gana),
        key="audit_ganas",
        placeholder="All gaṇas",
    )
    st.dataframe(
        [
            {
                "Index": mismatch.entry.base_index,
                "Gaṇa": mismatch.entry.gana,
                "Aupadeśika": mismatch.entry.aupadeshika,
                "Expected": mismatch.expected,
                "Derived": mismatch.actual,
                "Rules applied": ", ".join(mismatch.applied_sutras),
                "Stopped": mismatch.stop_reason.value,
            }
            for mismatch in audit.mismatches
            if not ganas or mismatch.entry.gana in ganas
        ],
        hide_index=True,
        width="stretch",
    )


def show_derivation() -> None:
    st.write("Choose a dhātu, artha, and pratyaya to follow the prakriyā.")
    roots = load_dhatupatha()
    with st.form("derivation"):
        root = st.selectbox(
            "Choose a dhātu",
            roots,
            index=None,
            placeholder="Search by form, index, or meaning",
            format_func=lambda entry: (
                f"{entry.base_index} · {entry.aupadeshika} · "
                f"{entry.artha} · {entry.meaning_english}"
            ),
            help="Search the list by typing part of a displayed entry.",
        )
        artha = st.selectbox(
            "अर्थ · Artha",
            ("भविष्यति",),
            key="artha_choice",
            help="The intended action is in the future.",
        )
        pratyaya = st.selectbox(
            "प्रत्यय · Pratyaya",
            ("तुमुन्",),
            index=None,
            placeholder="Choose a pratyaya (optional)",
            key="pratyaya_choice",
            help=(
                "तुमुन् expresses the future action intended as the purpose of "
                "another action: in order to … (3.3.10). "
                "Leave empty to derive only the dhātu."
            ),
        )
        submitted = st.form_submit_button("Run derivation", type="primary")

    if submitted:
        if root is None:
            st.warning("Choose a dhātu before running the derivation.")
        else:
            st.session_state["derivation_root"] = root
            st.session_state["derivation_artha"] = artha
            st.session_state["derivation_pratyaya"] = pratyaya
            st.session_state.pop("derivation_tumun", None)

    # Keep the chosen input, not a frozen result from an older rule registry.
    # Migrate sessions opened before this change without losing their selection.
    legacy = st.session_state.pop("derivation_result", None)
    if legacy is not None and "derivation_root" not in st.session_state:
        st.session_state["derivation_root"] = legacy[0]
    legacy_tumun = st.session_state.pop("derivation_tumun", False)
    if legacy_tumun and "derivation_pratyaya" not in st.session_state:
        st.session_state["derivation_artha"] = "भविष्यति"
        st.session_state["derivation_pratyaya"] = "तुमुन्"
    selected_root = st.session_state.get("derivation_root")
    if selected_root is not None:
        rules = None
        if (
            st.session_state.get("derivation_artha") == "भविष्यति"
            and st.session_state.get("derivation_pratyaya") == "तुमुन्"
        ):
            st.caption(
                "भविष्यति · तुमुन् · purpose infinitive (3.3.10). Results may be intermediate: "
                "इट् and subsequent changes are not yet implemented."
            )
            rules = (
                *(rule for key, rule in SUTRAS.items() if key != "3.3.10"),
                *VARTTIKAS.values(),
                *SOURCE_RULES.values(),
                TumunnvulauKriyayamKriyarthayam(purpose_infinitive=True),
            )
        show_result(
            selected_root, derive(DerivationState.from_forms(selected_root), rules)
        )
    else:
        st.info(
            "Choose a dhātu above to begin. Each element will appear as a card, "
            "with coloured tags for the saṃjñās assigned at each step."
        )


def show_sutras() -> None:
    st.header("Aṣṭādhyāyī · Sutras")
    entries = load_sutras()
    st.write(
        f"Browse all {len(entries):,} sūtras in the source catalogue. "
        "Explanation links open the notes for rules already added to this app."
    )
    st.caption(
        "Catalogue coverage is separate from engine coverage. "
        "Notes describe the current implementation, not a complete commentary."
    )

    selected_id = st.query_params.get("sutra")
    if selected_id is not None:
        rule = SUTRAS.get(selected_id)
        if rule is None:
            st.info("No explanation has been added for this sūtra yet.")
        else:
            st.subheader(f"{selected_id} · {rule.text}")
            if isinstance(rule, SupportingSutra):
                st.write(rule.description)
            else:
                st.write(type(rule).__doc__ or "This rule is registered in the engine.")
            st.caption(
                "Run a derivation in the Derive tab to see explanations of "
                "individual applications."
            )
            st.link_button(
                "Read source explanation",
                rule.source_url
                or f"https://ashtadhyayi.com/sutraani/{selected_id.replace('.', '/')}",
            )
        st.divider()

    query = st.text_input(
        "Search sutras", placeholder="Sūtra text or number, e.g. 1.3.2"
    )
    chapter_column, quarter_column = st.columns(2)
    chapter = chapter_column.selectbox(
        "Adhyāya",
        [None, *range(1, 9)],
        format_func=lambda value: "All adhyāyas" if value is None else str(value),
    )
    quarter = quarter_column.selectbox(
        "Pāda",
        [None, *range(1, 5)],
        format_func=lambda value: "All pādas" if value is None else str(value),
    )
    explained_only = st.checkbox("Only sutras with explanations")
    filtered = filter_sutras(entries, query, chapter, quarter)
    if explained_only:
        filtered = tuple(entry for entry in filtered if entry.sutra_id in SUTRAS)
    st.caption(f"{len(filtered):,} of {len(entries):,} sūtras")
    if not filtered:
        st.info(
            "No sutras match these filters. Clear the search or broaden the filters."
        )
        return
    st.dataframe(
        [
            {
                "Number": entry.sutra_id,
                "Sūtra": entry.text,
                "Explanation": (
                    f"?sutra={entry.sutra_id}" if entry.sutra_id in SUTRAS else None
                ),
            }
            for entry in filtered
        ],
        column_config={
            "Explanation": st.column_config.LinkColumn(
                "Explanation",
                display_text="Read explanation",
                help="Open the app's notes for this sūtra.",
            ),
        },
        hide_index=True,
        width="stretch",
        height=560,
    )
    st.caption(
        "Sūtra texts: [Ashtadhyayi.com source catalogue]"
        "(https://github.com/ashtadhyayi-com/data/blob/"
        "1ad4bfdf66bf73763e4be689d37382e46288bfe4/sutraani/data.txt). "
        "A blank explanation means notes have not been added yet."
    )


def main() -> None:
    st.set_page_config(page_title="Sanskrit Vyutpatti", page_icon="📖", layout="wide")
    st.html(app_styles())
    st.title("Sanskrit Vyutpatti")
    st.caption("Explore Sanskrit formation, one rule at a time.")
    derive_tab, audit_tab, sutras_tab = st.tabs(
        ["Derive", "Audit", "Sutras"],
        default="Sutras" if "sutra" in st.query_params else "Derive",
    )
    with derive_tab:
        show_derivation()
    with audit_tab:
        show_audit()
    with sutras_tab:
        show_sutras()
    with st.expander("About the source"):
        st.write(
            "Current coverage: sūtras 1.1.1–3, 1.1.46–47, 1.1.65, 1.2.27, 1.3.1–1.3.9, "
            "3.1.1–5, 3.1.25, 3.1.32, 3.3.10, 3.4.113–114, 6.1.64–65, 6.1.73, "
            "6.1.75, 7.1.58, 7.2.115–116, 7.3.84, 7.3.86, 8.2.1, 8.2.78, 8.3.24, "
            "8.4.40–41, 8.4.53, 8.4.58, and the इर्-इत् vārttika. "
            "This is not yet a complete word-derivation engine."
        )
        st.write(
            "Dhātupāṭha entries are from Ashtadhyayi.com. "
            "The repository's data notes document the snapshot and svara comparison."
        )
        st.link_button(
            "View Dhātupāṭha source",
            "https://github.com/ashtadhyayi-com/data/tree/1ad4bfdf66bf73763e4be689d37382e46288bfe4/dhatu",
        )


if __name__ == "__main__":
    main()
