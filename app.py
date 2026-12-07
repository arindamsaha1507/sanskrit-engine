"""Explore the current derivation engine with a Dhātupāṭha entry."""

import streamlit as st
from akshara.varnakaarya import get_shabda  # type: ignore[import-not-found, import-untyped]

from dhatupatha import Dhatu, load_dhatupatha
from resolver import DerivationResult, StopReason, derive
from step import DerivationState, ElementRef, Varna
from sutras import SUTRAS, VARTTIKAS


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


def show_result(root: Dhatu, result: DerivationResult) -> None:
    st.divider()
    st.header(f"Derivation: {root.aupadeshika}")
    st.caption(f"Dhātupāṭha {root.base_index} · {root.artha}")

    if result.stop_reason is StopReason.SETTLED:
        st.success("Settled: no further changes from the currently installed rules.")
    elif result.stop_reason is StopReason.UNRESOLVED:
        st.warning("Unresolved: the engine needs a rule-precedence decision.")
    else:
        st.error("Cycle detected: the engine returned to a previous state.")

    st.subheader("Visible form")
    st.write(visible_text(result.state))
    st.caption("A settled result does not necessarily represent a complete derivation.")

    st.subheader("Prakriyā · rule trace")
    st.caption(
        "Each step shows the visible form before and after the rule. "
        "A designation can change without changing the visible form."
    )
    if not result.steps:
        st.info("No state-changing rule was applied.")
    for number, step in enumerate(result.steps, start=1):
        with st.container(border=True):
            rule = SUTRAS.get(step.sutra) or VARTTIKAS.get(step.sutra)
            heading = f"{number}. {step.sutra}"
            if rule and rule.text:
                heading += f" · {rule.text}"
            st.markdown(f"**{heading}**")
            st.caption(f"Target: {target_text(step.before, step.targets)}")
            st.write(step.reason)
            before, after = st.columns(2)
            with before:
                st.caption("Before")
                st.write(visible_text(step.before))
            with after:
                st.caption("After")
                st.write(visible_text(step.after))
            if step.supporting_sutras:
                st.caption(f"Supporting rules: {', '.join(step.supporting_sutras)}")

    blocks = [decision for round_ in result.rounds for decision in round_.blocks]
    if blocks:
        st.subheader("Blocked applications")
        for decision in blocks:
            st.write(
                f"{decision.blocker.sutra} blocked {decision.candidate.sutra}"
                f" on {target_text(decision.candidate.before, decision.candidate.targets)}."
            )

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


def main() -> None:
    st.set_page_config(page_title="Sanskrit Vyutpatti", page_icon="📖")
    st.title("Sanskrit Vyutpatti")
    st.write("Explore how the current rules act on a Dhātupāṭha entry.")
    st.caption(
        "Current coverage: sūtras 1.3.1–1.3.9 and the इर्-इत् vārttika. "
        "This is not yet a complete word-derivation engine."
    )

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
        submitted = st.form_submit_button("Run derivation", type="primary")

    if submitted:
        if root is None:
            st.warning("Choose a dhātu before running the derivation.")
        else:
            st.session_state["derivation_result"] = (
                root,
                derive(DerivationState.from_forms(root)),
            )

    saved = st.session_state.get("derivation_result")
    if saved is not None:
        selected_root, result = saved
        show_result(selected_root, result)

    with st.expander("About the source"):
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
