"""A dedicated audit workspace, driven by the audit registry."""

import csv
import io

import streamlit as st

from audit_registry import AUDITS, AuditResult, run_audit
from dhatupatha import DATA_PATH


def audit_csv(result: AuditResult) -> str:
    stream = io.StringIO()
    if result.rows:
        writer = csv.DictWriter(stream, fieldnames=list(result.rows[0].as_record()))
        writer.writeheader()
        writer.writerows(row.as_record() for row in result.rows)
    return stream.getvalue()


def show_audits() -> None:
    st.title("Audit")
    st.write("Compare the engine’s results with reference forms, one audit at a time.")
    audit_id = st.selectbox(
        "Choose an audit",
        tuple(AUDITS),
        format_func=lambda key: AUDITS[key].title,
        key="audit_selection",
    )
    definition = AUDITS[audit_id]
    st.write(definition.description)
    st.link_button("View reference source", definition.source_url)
    result_key = f"audit_result_{audit_id}"
    paths = (
        (DATA_PATH, definition.reference_path)
        if definition.reference_path
        else (DATA_PATH,)
    )
    revision = tuple(
        (info.st_mtime_ns, info.st_size) for info in (p.stat() for p in paths)
    )
    saved = st.session_state.get(result_key)
    stale = saved is not None and (not isinstance(saved, tuple) or saved[0] != revision)
    if st.button("Run audit", type="primary") or stale:
        with st.spinner("Deriving and comparing forms…"):
            saved = (revision, run_audit(audit_id))
            st.session_state[result_key] = saved
    if saved is None:
        st.info("Run this audit to see matches, differences, and missing references.")
        return
    _, result = saved
    checked, matching, different, missing = st.columns(4)
    checked.metric("Compared", result.checked)
    matching.metric("Matching", result.count("Matching"))
    different.metric("Mismatching", result.count("Mismatching"))
    missing.metric(
        "Without reference",
        sum(not row.expected and row.status != "Excluded" for row in result.rows),
    )
    st.caption(
        f"{len(result.rows):,} records · {result.count('Excluded')} gaṇasūtras excluded · "
        f"{result.count('Unresolved')} unresolved · {result.count('Error')} errors. "
        "A match requires a settled derivation and a listed reference form."
    )
    st.download_button(
        "Download all results (CSV)",
        audit_csv(result),
        file_name=f"{audit_id}-audit.csv",
        mime="text/csv",
    )
    statuses = st.multiselect(
        "Status",
        ("Matching", "Mismatching", "Unresolved", "No reference", "Error", "Excluded"),
        default=["Mismatching", "Unresolved", "Error"],
        key=f"audit_status_{audit_id}",
    )
    ganas = st.multiselect(
        "Gaṇa",
        sorted({row.entry.gana for row in result.rows}),
        placeholder="All gaṇas",
        key=f"audit_gana_{audit_id}",
    )
    rows = [
        row.as_record()
        for row in result.rows
        if (not statuses or row.status in statuses)
        and (not ganas or row.entry.gana in ganas)
    ]
    if rows:
        st.dataframe(rows, hide_index=True, width="stretch", height=560)
    else:
        st.info("No results match these filters. Clear Status to see all results.")
