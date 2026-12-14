"""Find prepared outer dhātus for the selected kṛt affix."""

from step import DerivationState, ElementRef
from sutras.adhyaya_03.pada_01.sutra_005 import GuptijkidbhyahSan
from sutras.adhyaya_03.pada_01.sutra_006 import ManbadhadanShanbhyoDirghashcha
from sutras.adhyaya_03.pada_01.sutra_025 import SatyapadibhyahNic


def krt_attachment_targets(
    state: DerivationState,
) -> tuple[tuple[ElementRef, ...], ...]:
    if (
        SatyapadibhyahNic().find_targets(state)
        or GuptijkidbhyahSan().find_targets(state)
        or ManbadhadanShanbhyoDirghashcha().introduction_targets(state)
    ):
        return ()
    components = {ref for group in state.groups for ref in group.components}
    used = {link.base for link in state.attachments}
    roots = {fact.bearer for fact in state.designations if fact.name == "धातु"}
    refs = tuple(
        group.ref
        for group in state.groups
        if group.ref in roots
        and group.ref not in components | used
        and state.visible_varnas(group)
    )
    return (refs,) if refs else ()
