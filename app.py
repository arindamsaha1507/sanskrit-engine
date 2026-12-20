"""Explore the current derivation engine with a Dhātupāṭha entry."""

import re
from base64 import b64encode
from collections.abc import Iterable
from functools import cache
from html import escape
from pathlib import Path

import streamlit as st

from cards import state_cards
from dhatu_filters import ADVANCED_FILTERS, BASIC_FILTERS, filter_dhatus, filter_options
from dhatupatha import Dhatu, load_dhatupatha
from render import render_varnas, varna_text
from resolver import (
    BlockDecision,
    DerivationResult,
    ResolutionRound,
    StopReason,
    derive,
)
from step import DerivationState, ElementRef, RuleExplanation, Step
from sutra import SupportingSutra
from sutra_catalogue import TEACHING_SLIDES, filter_sutras, load_sutras
from sutras import SOURCE_RULES, SUTRAS, VARTTIKAS
from derivation_meanings import (
    ARTHA_CATEGORIES,
    ARTHA_DETAILS,
    ARTHA_SOURCE,
    available_arthas,
    available_pratyayas,
)
from derivation_options import (
    kartari_tavyat_rules,
    kelimar_rules,
    krtya_rules,
    tumun_rules,
    verbal_derivation_state,
)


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
    rule = SUTRAS.get(detail.sutra) or VARTTIKAS.get(detail.sutra)
    title = detail.sutra
    if rule and rule.text:
        title += f" · {rule.text}"
    if rule and rule.source_url:
        title = f"[{title}]({rule.source_url})"
    st.markdown(f"**{title}**")
    if isinstance(rule, SupportingSutra):
        st.write(rule.description)
    st.write(detail.reason)


def rule_label(sutra_id: str, prefix: str = "") -> str:
    rule = SUTRAS.get(sutra_id) or VARTTIKAS.get(sutra_id) or SOURCE_RULES.get(sutra_id)
    title = f"{prefix}{sutra_id}"
    if rule and rule.text:
        title += f" · {rule.text}"
    if sutra_id in SUTRAS:
        return f"[{title}](?sutra={sutra_id})"
    if rule and rule.source_url and sutra_id.startswith("ganasutra."):
        return f"[{title}]({rule.source_url})"
    return title


def application_target(step: Step) -> str:
    return target_text(step.before, step.targets) or "Whole state"


def application_effect(step: Step, arrow: str = "→") -> str:
    before, after = step.before.visible_varnas(), step.after.visible_varnas()
    start, end_before, end_after = 0, len(before), len(after)
    # Stable occurrence IDs keep inserted and removed sounds at their junction.
    while start < min(end_before, end_after) and before[start] == after[start]:
        start += 1
    while (
        min(end_before, end_after) > start
        and before[end_before - 1] == after[end_after - 1]
    ):
        end_before -= 1
        end_after -= 1
    left = render_varnas(before[start:end_before])
    right = render_varnas(after[start:end_after])
    if left != right:
        return f"{left or '∅'} {arrow} {right or '∅'}"
    added = dict.fromkeys(
        fact.name
        for fact in step.after.designations
        if fact not in step.before.designations
    )
    return f"+ {', '.join(added)}" if added else application_target(step)


def resolution_rule(sutra_id: str, *, source: bool = False) -> str:
    rule = SUTRAS.get(sutra_id) or VARTTIKAS.get(sutra_id) or SOURCE_RULES.get(sutra_id)
    title = f"{sutra_id} · {rule.text}" if rule and rule.text else sutra_id
    if rule and rule.text and sutra_id not in SUTRAS:
        title = rule.text
    url = f"?sutra={sutra_id}" if sutra_id in SUTRAS and not source else None
    url = url or (rule.source_url if rule else None)
    label = escape(title)
    if url:
        label = f'<a href="{escape(url, quote=True)}">{label}</a>'
    return f"<strong>{label}</strong>"


def resolution_reason(reason: str) -> str:
    parts = re.split(r"\b(\d+\.\d+\.\d+)\b", reason)
    return "".join(
        resolution_rule(part) if index % 2 and part in SUTRAS else escape(part)
        for index, part in enumerate(parts)
    )


def teaching_slide_links(sutra_ids: Iterable[str]) -> str:
    references = dict.fromkeys(
        reference
        for sutra_id in sutra_ids
        for reference in TEACHING_SLIDES.get(sutra_id, ())
    )
    if not references:
        return ""
    links = "".join(
        f'<li><a href="{escape(reference.url, quote=True)}" target="_blank" '
        f'rel="noopener noreferrer">{escape(reference.label)}</a></li>'
        for reference in references
    )
    return f'<div class="sv-teaching-sources"><p><strong>Teaching slides</strong></p><ul>{links}</ul></div>'


def block_summary(decision: BlockDecision) -> str:
    reason = f"⊣ Blocked by {resolution_rule(decision.blocker.sutra)}"
    if decision.explanation and decision.explanation.summary:
        reason += f" · {resolution_reason(decision.explanation.summary)}"
    elif decision.explanation and decision.explanation.sutra != decision.blocker.sutra:
        reason += f" · {resolution_rule(decision.explanation.sutra)}"
    return reason


def resolution_panel(round_: ResolutionRound) -> str:
    applications = (*round_.candidates, *round_.deferred)
    if len({step.sutra for step in applications}) < 2 and not round_.conflicts:
        return ""

    selected = round_.selected
    waiting = tuple(
        step
        for step in round_.candidates
        if step != selected
        and step.before != step.after
        and all(step != decision.candidate for decision in round_.blocks)
    )
    all_blocks = (
        *round_.blocks,
        *(b for d in round_.deferrals for b in d.existing_blocks),
    )
    paragraphs = [
        '<section class="sv-resolution" aria-label="Rule resolution">'
        "<h4>Rule resolution</h4>"
    ]
    if selected is None:
        paragraphs.append(
            '<p class="sv-resolution-outcome">Unresolved · no rule applied</p>'
            if round_.conflicts
            else '<p class="sv-resolution-outcome">No state-changing rule applied</p>'
        )

    ordered = (
        (selected, *(step for step in applications if step != selected))
        if selected
        else applications
    )
    paragraphs.append('<ul class="sv-resolution-list">')
    for step in ordered:
        blocks = [decision for decision in all_blocks if decision.candidate == step]
        deferral = next((d for d in round_.deferrals if d.candidate == step), None)
        conflicts = [
            conflict for conflict in round_.conflicts if step in conflict.applications
        ]
        reasons = []
        if step == selected:
            status, colour = "Applied", "applied"
        elif deferral:
            status, colour = "Deferred", "deferred"
            reasons.append(resolution_reason(deferral.reason))
        elif blocks:
            status, colour = "Blocked", "blocked"
        elif conflicts:
            status, colour = "Unresolved", "blocked"
            for conflict in conflicts:
                opponents = ", ".join(
                    resolution_rule(other.sutra)
                    for other in conflict.applications
                    if other != step
                )
                reasons.append(f"{opponents} · {escape(conflict.reason)}")
        elif step in waiting:
            status, colour = (
                ("Eligible", "neutral")
                if selected is None
                else ("Either order", "either")
            )
            if selected:
                reasons.append("Same result in either order.")
        elif any(decision.blocker == step for decision in all_blocks):
            # Its full name and evidence appear beside the application it blocks.
            continue
        else:
            status, colour = "No state change", "neutral"

        effect = application_effect(step, "↛" if blocks else "→")
        if step == selected and visible_text(step.before) != visible_text(step.after):
            effect = f"{visible_text(step.before)} → {visible_text(step.after)}"
        reasons.extend(block_summary(decision) for decision in blocks)
        paragraphs.append(
            '<li><div class="sv-resolution-rule">'
            f"{resolution_rule(step.sutra)}"
            f'<span class="sv-resolution-status sv-resolution-status--{colour}">{status}</span>'
            "</div>"
            f'<p class="sv-resolution-intent">{escape(effect)}</p>'
            + "".join(
                f'<p class="sv-resolution-reason">{reason}</p>' for reason in reasons
            )
            + "</li>"
        )
    paragraphs.append("</ul><details><summary>Explanations</summary>")
    for step in applications:
        paragraphs.append(
            f"<p>{resolution_rule(step.sutra)} · {escape(application_target(step))}</p>"
            f'<p class="sv-resolution-intent">{escape(step.reason)}</p>'
        )
        for decision in all_blocks:
            if decision.candidate == step and decision.explanation:
                detail = decision.explanation
                paragraphs.append(
                    f"<p>{resolution_rule(detail.sutra, source=True)} · {escape(detail.reason)}</p>"
                )
    citation_ids = [step.sutra for step in applications]
    for deferral in round_.deferrals:
        citation_ids.extend(re.findall(r"\b\d+\.\d+\.\d+\b", deferral.reason))
    for decision in all_blocks:
        if decision.explanation:
            citation_ids.append(decision.explanation.sutra)
            citation_ids.extend(
                re.findall(r"\b\d+\.\d+\.\d+\b", decision.explanation.summary or "")
            )
    paragraphs.append(teaching_slide_links(citation_ids))
    paragraphs.append("</details></section>")
    return "".join(paragraphs)


def show_applied_step(number: int, step: Step) -> None:
    if step.after.tripadi_started and not step.before.tripadi_started:
        st.markdown("सपादसप्ताध्यायी complete → त्रिपादी begins · " + rule_label("8.2.1"))
    st.markdown(f"**{rule_label(step.sutra, f'{number}. ')}**")
    st.caption(f"Target: {application_target(step)}")
    st.write(step.reason)
    if step.supporting_sutras:
        st.caption(f"Supporting rules: {', '.join(step.supporting_sutras)}")
    slide_links = teaching_slide_links((step.sutra, *step.supporting_sutras))
    if step.rule_explanations or slide_links:
        with st.expander("Rule details"):
            for detail in step.rule_explanations:
                show_rule_explanation(detail)
            if slide_links:
                st.html(slide_links)


def show_result(root: Dhatu, result: DerivationResult) -> None:
    st.subheader(f"Derivation: {root.aupadeshika}")
    prefix = f" · उपसर्ग {root.required_upasarga}" if root.required_upasarga else ""
    st.caption(f"Dhātupāṭha {root.base_index} · {root.artha}{prefix}")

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
        '<span class="sv-tag sv-tag--other">उपसर्ग</span>'
        "<span>Tags belong to the element or sound beside them.</span></div>"
    )
    steps = result.steps
    if not steps:
        st.info("No state-changing rule was applied.")
    st.caption("Initial state" if steps else "Current state")
    st.html(state_cards(steps[0].before if steps else result.state))
    for number, round_ in enumerate(result.rounds, start=1):
        step = round_.selected
        panel = resolution_panel(round_)
        if step is None:
            if panel:
                st.html(panel)
            continue
        with st.container(key=f"sutra-link-{number}"):
            if panel:
                trace, resolution = st.columns([5, 7], gap="medium")
                with trace:
                    show_applied_step(number, step)
                resolution.html(panel)
            else:
                show_applied_step(number, step)
        st.html(state_cards(step.after, previous=step.before, targets=step.targets))


def clear_dhatu_filters() -> None:
    for key in (*BASIC_FILTERS, *ADVANCED_FILTERS, "exclude"):
        st.session_state.pop(f"dhatu_filter_{key}", None)


def show_dhatu_filters(roots: tuple[Dhatu, ...]) -> tuple[Dhatu, ...]:
    options = filter_options(roots)
    selected: dict[str, list[str]] = {}
    excluded: list[str] = []
    labels = BASIC_FILTERS | ADVANCED_FILTERS
    for title, facets in (
        ("Filter dhātus", BASIC_FILTERS),
        ("Advanced dhātu filters", ADVANCED_FILTERS),
    ):
        with st.expander(title):
            fields = tuple(facets.items())
            for offset in range(0, len(fields), 3):
                row = fields[offset : offset + 3]
                for column, (key, label) in zip(st.columns(len(row)), row):
                    selected[key] = column.multiselect(
                        label,
                        options[key],
                        placeholder="Any",
                        key=f"dhatu_filter_{key}",
                    )
            if facets is ADVANCED_FILTERS:
                excluded = st.multiselect(
                    "Exclude selected values in",
                    tuple(labels),
                    format_func=labels.__getitem__,
                    placeholder="Choose filters to invert",
                    help="For each selected filter, exclude entries matching its chosen values.",
                    key="dhatu_filter_exclude",
                )
    matching = filter_dhatus(roots, selected, excluded)
    if any(selected.values()) or excluded:
        st.caption(f"{len(matching):,} of {len(roots):,} entries match")
        st.button(
            "Clear filters", key="clear_dhatu_filters", on_click=clear_dhatu_filters
        )
    return matching


def show_derivation() -> None:
    st.write("Choose a dhātu, then a pratyaya and its intended use.")
    roots = load_dhatupatha()
    with st.container(key="derivation-controls", border=True):
        matching = show_dhatu_filters(roots)
        if st.session_state.get("dhatu_choice") not in matching:
            st.session_state.pop("dhatu_choice", None)
        root = st.selectbox(
            "Choose a dhātu",
            matching,
            index=None,
            key="dhatu_choice",
            placeholder="Search by form, index, or meaning",
            format_func=lambda entry: (
                f"{entry.base_index} · {entry.aupadeshika} · "
                f"{entry.artha} · {entry.meaning_english}"
            ),
            help="Search the list by typing part of a displayed entry.",
            disabled=not matching,
        )
        if not matching:
            st.info("No entries match these filters.")
        is_ganasutra = root is not None and "ganasutra" in root.tags
        if is_ganasutra:
            st.info("This entry is a गणसूत्र. Choose a धातु to run a derivation.")
        affixes = available_pratyayas(root)
        pratyaya = st.selectbox(
            "प्रत्यय · Affix",
            affixes,
            index=None,
            placeholder="Leave empty to prepare the dhātu"
            if affixes
            else "Choose a dhātu first",
            key="pratyaya_choice",
            disabled=not affixes,
        )
        arthas = available_arthas(root, pratyaya) if root and pratyaya else {}
        categories = tuple(arthas)
        if st.session_state.get("artha_choice") not in categories:
            st.session_state.pop("artha_choice", None)
        category = st.selectbox(
            "अर्थ · Main category",
            categories,
            index=0 if len(categories) == 1 else None,
            placeholder="Choose a pratyaya first",
            format_func=lambda key: f"{key} · {ARTHA_CATEGORIES[key]}",
            disabled=not categories,
            key="artha_choice",
        )
        details = arthas[category] if category is not None else ()
        if st.session_state.get("artha_detail") not in details:
            st.session_state.pop("artha_detail", None)
        detail = st.selectbox(
            "विशेषः · Specific use",
            details,
            index=0 if len(details) == 1 else None,
            placeholder="Choose a specific use"
            if details
            else "Choose a pratyaya first",
            format_func=lambda key: ARTHA_DETAILS[key].label,
            disabled=not details,
            key="artha_detail",
        )
        if detail:
            st.caption(ARTHA_DETAILS[detail].explanation)
        if pratyaya == "केलिमर्":
            st.caption(
                "Reference examples are पचेलिम and भिदेलिम. Other roots give unverified forms."
            )

        submitted = st.button(
            "Run derivation",
            type="primary",
            key="run_derivation",
            disabled=not affixes or bool(pratyaya and not detail),
        )
        with st.expander("All 12 artha categories"):
            st.markdown(
                "\n".join(
                    f"- **{name}** · {meaning}"
                    for name, meaning in ARTHA_CATEGORIES.items()
                )
            )
            st.markdown(f"[Kṛdantaprakaraṇam course index]({ARTHA_SOURCE})")

    if submitted and root is not None:
        st.session_state["derivation_root"] = root
        st.session_state["derivation_artha"] = detail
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
        selected_affix = st.session_state.get("derivation_pratyaya")
        selected_artha = st.session_state.get("derivation_artha")
        if selected_affix:
            context = available_arthas(selected_root, selected_affix)
            # The earlier selector combined these two uses with the same rule set.
            if selected_artha == "भावे / कर्मणि":
                selected_artha = "भावे"
            category = next(
                (
                    name
                    for name, choices in context.items()
                    if selected_artha in choices
                ),
                None,
            )
            if category is None or selected_artha is None:
                return
            st.caption(
                f"{category} · {selected_affix} · {ARTHA_DETAILS[selected_artha].label}"
            )
        if selected_affix == "तुमुन्":
            rules = tumun_rules()
        elif selected_affix == "तव्यत्" and selected_artha == "कर्तरि":
            rules = kartari_tavyat_rules()
        elif selected_affix in ("तव्य", "तव्यत्", "अनीयर्", "यत्"):
            rules = krtya_rules(selected_affix, sense=selected_artha)
        elif selected_affix == "केलिमर्":
            rules = kelimar_rules()
        show_result(
            selected_root, derive(verbal_derivation_state(selected_root), rules)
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
            slide_links = teaching_slide_links((selected_id,))
            if slide_links:
                st.html(slide_links)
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


def show_workspace() -> None:
    derive_tab, sutras_tab = st.tabs(
        ["Derive", "Sutras"],
        default="Sutras" if "sutra" in st.query_params else "Derive",
    )
    with derive_tab:
        show_derivation()
    with sutras_tab:
        show_sutras()


def main() -> None:
    st.set_page_config(page_title="Sanskrit Vyutpatti", page_icon="📖", layout="wide")
    st.html(app_styles())
    st.title("Sanskrit Vyutpatti")
    st.caption("Explore Sanskrit formation, one rule at a time.")
    page = st.navigation(
        [
            st.Page(show_workspace, title="Derive & Sutras", default=True),
            st.Page("app_pages/audit.py", title="Audit", url_path="audit"),
        ]
    )
    page.run()
    with st.expander("About the source"):
        st.write(
            "Current coverage: sūtras 1.1.1–3, 1.1.5–6, 1.1.46–47, 1.1.65, 1.2.1–2, 1.2.27, 1.3.1–1.3.9, 1.4.59, "
            "2.4.35, 2.4.52–54, 2.4.56, 3.1.1–6, 3.1.25, 3.1.32, 3.1.95–96, 3.3.10, 3.4.113–114, 6.1.4, 6.1.6, 6.1.9, 6.1.16, 6.1.45, 6.1.50, 6.1.58, 6.1.64–65, 6.1.73, "
            "6.1.75, 6.1.77–78, 6.1.101, 6.3.111–112, 6.4.48, 6.4.51, 6.4.77, 6.4.82, 6.4.89, 6.4.92, 6.4.112, 7.1.58, 7.1.60–64, 7.1.101, 7.2.10, 7.2.35, 7.2.37, 7.2.114–116, 7.3.36, 7.3.84, 7.3.86, 8.2.1, 8.2.18, 8.2.29–32, 8.2.34, 8.2.36, 8.2.39–40, 8.2.78, 8.3.13, 8.3.24, "
            "7.4.53, 7.4.59–60, 7.4.62, 7.4.79, 8.2.37, 8.4.1–2, 8.4.40–41, 8.4.53, 8.4.55, 8.4.58, and vārttikas including इर्-इत् and व्यचेः कुटादित्वमनसि. "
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
