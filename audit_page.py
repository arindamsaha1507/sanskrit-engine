"""A dedicated audit workspace, driven by the audit registry."""

import csv
import io
from collections import Counter, defaultdict
from html import escape

import streamlit as st

from audit_registry import AUDITS, AuditResult, AuditRow, run_audit
from dhatupatha import DATA_PATH, GANA_NAMES


STATUS_CLASSES = {
    "Matching": "match",
    "Mismatching": "mismatch",
    "Unresolved": "unresolved",
    "No reference": "missing",
    "Error": "error",
    "Excluded": "excluded",
}


def _square(row: AuditRow) -> str:
    entry = row.entry
    title = escape(f"{entry.base_index} · {entry.dhatu} · {row.status}")
    status = STATUS_CLASSES[row.status]
    return f'<span class="sv-audit-square sv-audit-{status}" title="{title}"></span>'


def audit_overview(result: AuditResult) -> str:
    """Render the full audit in Dhātupāṭha order, independent of table filters."""
    counts = Counter(row.status for row in result.rows)
    legend = "".join(
        f'<li><span aria-hidden="true" class="sv-audit-square sv-audit-{style}"></span>'
        f'{label}<span class="sv-audit-count">{counts[label]:,}</span></li>'
        for label, style in STATUS_CLASSES.items()
    )
    by_gana: dict[int, list[AuditRow]] = defaultdict(list)
    for row in result.rows:
        by_gana[row.entry.gana].append(row)

    groups = []
    for gana, rows in sorted(by_gana.items()):
        rows.sort(key=lambda row: row.entry.base_index)
        columns = "".join(
            '<div class="sv-audit-column">'
            + "".join(_square(row) for row in rows[start : start + 7])
            + "</div>"
            for start in range(0, len(rows), 7)
        )
        name = escape(GANA_NAMES.get(gana, f"Gaṇa {gana}"))
        groups.append(
            '<div class="sv-audit-gana">'
            f'<span class="sv-audit-gana-name" lang="sa">{name}</span>'
            f'<div class="sv-audit-cells">{columns}</div></div>'
        )

    return (
        '<div class="sv-audit-overview">'
        f'<ul class="sv-audit-legend" aria-label="Audit status totals">{legend}</ul>'
        f'<div class="sv-audit-groups" aria-hidden="true">{"".join(groups)}</div></div>'
    )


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
    st.subheader("Dhātu overview")
    st.caption("Each square is one record. Hover for its index, dhātu, and status.")
    st.html(audit_overview(result))

    st.subheader("Result details")
    st.download_button(
        "Download all results (CSV)",
        audit_csv(result),
        file_name=f"{audit_id}-audit.csv",
        mime="text/csv",
    )
    statuses = st.multiselect(
        "Status",
        tuple(STATUS_CLASSES),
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
