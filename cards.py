"""Accessible element cards for derivation states, with bearer-scoped saṃjñās."""

from html import escape

from dhatupatha import original_dhatu_reference
from render import render_varnas, varna_text
from step import DerivationState, Designation, ElementRef, VarnaGroup
from sutras import VARTTIKAS

GANA_NAMES = {
    1: "भ्वादि",
    2: "अदादि",
    3: "जुहोत्यादि",
    4: "दिवादि",
    5: "स्वादि",
    6: "तुदादि",
    7: "रुधादि",
    8: "तनादि",
    9: "क्र्यादि",
    10: "चुरादि",
}

TAG_STYLES = {
    "धातु": "root",
    "मित्": "root",
    "अभ्यास": "root",
    "अभ्यस्त": "root",
    "प्रत्यय": "affix",
    "सनादि": "affix",
    "सार्वधातुक": "affix",
    "आर्धधातुक": "affix",
    "ङित्": "affix",
    "विभक्ति": "affix",
    "तद्धित": "affix",
    "कृत्": "affix",
    "इत्": "marker",
    "उपदेश": "source",
    "उच्चारणार्थ": "source",
    "निर्देशार्थ": "source",
}

ATIDESHA_LABELS = {"ङिद्वत्": "ङित्", "कुटादिवत्": "कुटादिवत् धातु"}


def designation_tag(fact: Designation, previous: DerivationState | None) -> str:
    treatment = ATIDESHA_LABELS.get(fact.name)
    style = "atidesha" if treatment else TAG_STYLES.get(fact.name, "other")
    is_new = previous is not None and fact not in previous.designations
    origin = "Input designation" if fact.sutra == "0.0.0" else fact.sutra
    href = None
    if (
        len(fact.sutra.split(".")) == 3
        and all(part.isdigit() for part in fact.sutra.split("."))
        and fact.sutra != "0.0.0"
    ):
        href = f"?sutra={fact.sutra}"
    label = escape(fact.name)
    description = f"{fact.name}: {origin}"
    if treatment:
        varttika = VARTTIKAS.get(fact.sutra)
        if varttika:
            href = varttika.source_url
            origin = varttika.text
        reference = "वार्त्तिक" if varttika else origin
        label = (
            f'<span lang="sa">{escape(treatment)}</span>'
            f'<span class="sv-atidesha-source">अतिदेश · {escape(reference)}</span>'
        )
        description = (
            f"The base is treated as कुटादि before this affix under {origin}"
            if fact.name == "कुटादिवत्"
            else f"Treated as {treatment} under {origin}"
        )
    if is_new:
        label += '<span class="sv-new">new</span>'
        description += "; newly assigned"
    attrs = (
        f'class="sv-tag sv-tag--{style}" '
        f'title="{escape(origin, quote=True)}" '
        f'aria-label="{escape(description, quote=True)}"'
    )
    if href:
        return (
            f'<a {attrs} href="{escape(href, quote=True)}" '
            f'target="_blank" rel="noopener noreferrer">{label}</a>'
        )
    return f"<span {attrs}>{label}</span>"


def state_cards(
    state: DerivationState,
    *,
    previous: DerivationState | None = None,
    targets: tuple[ElementRef, ...] = (),
) -> str:
    """Render top-level elements; marker subgroups stay inside their bearer card."""
    varnas = {varna.ref: varna for varna in state.varnas}
    visible = {varna.ref for varna in state.visible_varnas()}
    abhyasas = {fact.bearer for fact in state.designations if fact.name == "अभ्यास"}
    # Source elements are independent cards. Strictly contained auxiliary groups
    # (e.g. डु marked as इत्) annotate their parent rather than duplicating it.
    top_groups = [
        group
        for group in state.groups
        if group.dhatupatha_entry is not None
        or group.pratyaya is not None
        or group.pratipadika is not None
        or bool(group.components)
        or group.ref in abhyasas
        or not any(
            group.ref != parent.ref
            and set(group.members) <= set(parent.members)
            and (
                set(group.members) < set(parent.members)
                or parent.dhatupatha_entry is not None
                or parent.pratyaya is not None
                or parent.pratipadika is not None
            )
            for parent in state.groups
        )
    ]
    covered = {member for group in top_groups for member in group.members}
    for varna in state.varnas:
        if varna.ref not in covered:
            top_groups.append(VarnaGroup(varna.ref, (varna.ref,), varna_text(varna)))
    top_groups.sort(
        key=lambda g: min(
            (
                index
                for index, varna in enumerate(state.varnas)
                if varna.ref in g.members
            ),
            default=len(state.varnas),
        )
    )
    cards: dict[ElementRef, str] = {}
    for group in top_groups:
        members = set(group.members)
        affected = (
            group.ref in targets
            or bool(members.intersection(targets))
            or any(
                child.ref in targets and set(child.members) <= members
                for child in state.groups
            )
        )
        current = render_varnas(state.visible_varnas(group))
        group_facts = state.designations_for(group.ref)
        tags = "".join(designation_tag(f, previous) for f in group_facts)
        notes = []
        children = [
            g for g in state.groups if g not in top_groups and set(g.members) <= members
        ]
        for child in children:
            facts = state.designations_for(child.ref)
            if not facts and child.elision is None:
                continue
            text = render_varnas(tuple(varnas[r] for r in child.members if r in varnas))
            hidden = not any(ref in visible for ref in child.members)
            notes.append(_note(text, facts, hidden, previous))
        for ref in group.members:
            facts = state.designations_for(ref)
            if facts and ref in varnas and ref != group.ref:
                notes.append(
                    _note(varna_text(varnas[ref]), facts, ref not in visible, previous)
                )
        if group.dhatupatha_entry is not None:
            entry = group.dhatupatha_entry
            gana = GANA_NAMES.get(entry.gana)
            gana_label = f"{gana} गण ({entry.gana})" if gana else f"Gaṇa {entry.gana}"
            context_parts = [f"Dhātupāṭha {entry.base_index}", gana_label]
            if entry.antarganas:
                context_parts.append("अन्तर्गण " + ", ".join(entry.antarganas))
            context_parts.append(entry.artha)
            context = " · ".join(context_parts)
        elif group.pratyaya is not None:
            context = f"Introduced by {group.pratyaya.introduced_by}"
        elif group.pratipadika is not None:
            context = (
                "Prātipadika · verbal use"
                if group.pratipadika.dhatvartha
                else "Prātipadika"
            )
        elif group.components and any(fact.name == "प्रातिपदिक" for fact in group_facts):
            context = "Derived prātipadika"
        elif group.components:
            context = "Derived dhātu · base + सनादि"
        elif group.ref in abhyasas:
            context = "Reduplicated portion"
        else:
            context = "Element"
        state_label = '<span class="sv-target">Rule target</span>' if affected else ""
        original = (
            f'<div class="sv-original">Taught form <span lang="sa">{escape(group.original_form)}</span></div>'
            if current != group.original_form
            else ""
        )
        if group.dhatupatha_entry is not None:
            reference = original_dhatu_reference(group.dhatupatha_entry)
            original = (
                '<div class="sv-original">Original dhātu '
                f'<span lang="sa">{escape(reference.aupadeshika)}</span>'
                f' · <a href="{escape(reference.source_url, quote=True)}" '
                'target="_blank" rel="noopener noreferrer">'
                f"{escape(reference.source_name)}</a></div>"
            )
        elided = (
            '<span class="sv-elision">No visible sounds · '
            + (escape(group.elision.value) if group.elision else "लोप")
            + "</span>"
            if not current
            else ""
        )
        notes_html = (
            '<div class="sv-notes">' + "".join(notes) + "</div>" if notes else ""
        )
        if group.components:
            original = ""
            notes_html = ""
        cards[group.ref] = (
            f'<article class="sv-card" aria-label="{escape(group.original_form, quote=True)} element">'
            f'<div class="sv-card-context">{escape(context)}{state_label}</div>'
            f'<div class="sv-form" lang="sa">{escape(current) or "∅"}</div>'
            f'{elided}{original}<div class="sv-tags">{tags}</div>{notes_html}</article>'
        )
    if not cards:
        return '<p class="sv-empty">No elements in this state.</p>'
    groups_by_ref = {g.ref: g for g in top_groups}
    nested_refs = {ref for g in top_groups for ref in g.components}

    def nested_card(ref: ElementRef) -> str:
        card = cards[ref]
        components = groups_by_ref[ref].components
        if components:
            children_html = (
                '<div class="sv-components">'
                + "".join(nested_card(child) for child in components)
                + "</div>"
            )
            card = card.removesuffix("</article>") + children_html + "</article>"
        return card

    return (
        '<div class="sv-elements">'
        + "".join(nested_card(g.ref) for g in top_groups if g.ref not in nested_refs)
        + "</div>"
    )


def _note(
    text: str,
    facts: tuple[Designation, ...],
    hidden: bool,
    previous: DerivationState | None,
) -> str:
    sound = (
        f'<del lang="sa">{escape(text)}</del>'
        if hidden
        else f'<span lang="sa">{escape(text)}</span>'
    )
    tags = "".join(designation_tag(f, previous) for f in facts)
    status = '<span class="sv-lopa">लोप · hidden</span>' if hidden else ""
    return f'<div class="sv-note"><span class="sv-note-sound">{sound}</span>{tags}{status}</div>'
