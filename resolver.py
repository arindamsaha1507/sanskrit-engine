"""Resolve explicit rule competition and advance one derivation step at a time."""

from collections.abc import Iterable
from dataclasses import dataclass, replace
from enum import Enum
from itertools import combinations

from step import (
    BlockedApplication,
    DerivationState,
    ElementRef,
    RuleExplanation,
    Step,
    VarnaGroup,
)
from sutra import Sutra
from sutras import SOURCE_RULES, SUTRAS, VARTTIKAS
from sutras.adhyaya_08.pada_02.sutra_001 import PurvatraAsiddham


class StopReason(Enum):
    SETTLED = "settled"
    UNRESOLVED = "unresolved"
    CYCLE = "cycle"


@dataclass(frozen=True, slots=True)
class BlockDecision:
    blocker: Step
    candidate: Step
    explanation: RuleExplanation | None = None


@dataclass(frozen=True, slots=True)
class Conflict:
    applications: tuple[Step, ...]
    reason: str


@dataclass(frozen=True, slots=True)
class Deferral:
    candidate: Step
    reason: str
    existing_blocks: tuple[BlockDecision, ...] = ()


@dataclass(frozen=True, slots=True)
class ResolutionRound:
    state: DerivationState
    candidates: tuple[Step, ...]
    blocks: tuple[BlockDecision, ...]
    selected: Step | None = None
    conflicts: tuple[Conflict, ...] = ()
    deferrals: tuple[Deferral, ...] = ()

    @property
    def deferred(self) -> tuple[Step, ...]:
        return tuple(decision.candidate for decision in self.deferrals)


@dataclass(frozen=True, slots=True)
class DerivationResult:
    state: DerivationState
    rounds: tuple[ResolutionRound, ...]
    stop_reason: StopReason

    @property
    def steps(self) -> tuple[Step, ...]:
        return tuple(round_.selected for round_ in self.rounds if round_.selected)


def _key(step: Step) -> BlockedApplication:
    return BlockedApplication(step.sutra, step.targets)


def _blocks(step: Step) -> tuple[BlockedApplication, ...]:
    if step.blocked_sutra is not None:
        return (
            BlockedApplication(step.blocked_sutra, step.targets),
            *step.blocked_applications,
        )
    return step.blocked_applications


def _is_upadesha_rule(step: Step) -> bool:
    return step.sutra.startswith(
        ("1.3.", "varttika.ir-it", "source.pronunciation", "source.citation")
    )


def _propose(
    state: DerivationState, rules: tuple[Sutra, ...]
) -> tuple[tuple[Step, ...], tuple[Deferral, ...]]:
    if PurvatraAsiddham.has_started(state):
        rules = tuple(
            rule
            for rule in rules
            if rule.depends_on_tripadi or PurvatraAsiddham.in_tripadi(rule.sutra_id)
        )
    steps = tuple(step for rule in rules for step in rule.propose(state))
    deferrals: list[Deferral] = []

    def hold(
        candidates: tuple[Step, ...],
        deferred: tuple[Step, ...],
        reason: str,
        blocks: tuple[BlockDecision, ...] = (),
    ) -> tuple[Step, ...]:
        deferrals.extend(
            Deferral(step, reason, tuple(b for b in blocks if b.candidate == step))
            for step in deferred
        )
        return tuple(step for step in candidates if step not in deferred)

    # Affix-specific इत् rules require प्रत्यय-संज्ञा. Establish it before
    # collecting markers, so तस्य लोपः still removes them in one batch.
    designating = tuple(step for step in steps if step.sutra == "3.1.1")
    if designating:
        return designating, tuple(
            Deferral(
                step,
                "3.1.1 प्रत्यय-संज्ञा first",
            )
            for step in steps
            if step not in designating
        )
    introducing = {rule.sutra_id for rule in rules if rule.introduces_pratyaya}
    affix_introductions = tuple(
        step
        for step in steps
        if step.sutra in introducing
        and step.before.attachments != step.after.attachments
    )
    # Prepare the taught base before introducing an affix. This is an engine
    # phase boundary, not a general precedence claim between unrelated sūtras.
    preparation_choices, _, _ = _resolve_blocks(steps)
    preparation = any(
        step not in affix_introductions
        and not PurvatraAsiddham.in_tripadi(step.sutra)
        and step.before != step.after
        for step in preparation_choices
    )
    affix_deferred = affix_introductions if preparation else ()
    if any(step.sutra == "3.1.5" for step in affix_introductions):
        # Apply the two lexical सन् introductions in order when different
        # roots in the same state qualify for them.
        affix_deferred = tuple(
            step for step in affix_introductions if preparation or step.sutra == "3.1.6"
        )
    pending = tuple(step for step in steps if step not in affix_deferred)
    # Take the selected आय/ईयङ् branch before testing the same base for a kṛt affix.
    ayadi = {"3.1.28", "3.1.29"}
    ayadi_bases = {
        ref for step in pending if step.sutra in ayadi for ref in step.targets
    }
    pending = hold(
        pending,
        tuple(
            step
            for step in pending
            if step in affix_introductions
            and step.sutra not in ayadi
            and ayadi_bases.intersection(step.targets)
        ),
        "Prepare the selected आय/ईयङ् base before attaching the kṛt affix",
    )
    active_pending, _, _ = _resolve_blocks(pending)
    kept, deferred = PurvatraAsiddham.defer(pending, active_pending)
    deferrals.extend(
        Deferral(
            step,
            "8.2.1 · earlier rules first",
        )
        for step in deferred
    )
    deferrals.extend(
        Deferral(
            step,
            "Base preparation first" if preparation else "3.1.5 before 3.1.6",
        )
        for step in affix_deferred
    )
    # Process इत् and explicit non-root material before other kāryas apply.
    active, _, _ = _resolve_blocks(kept)
    if any(_is_upadesha_rule(step) and step.before != step.after for step in active):
        kept = hold(
            kept,
            tuple(step for step in kept if not _is_upadesha_rule(step)),
            "उपदेश preparation first · इत् and लोप",
        )
    # Finish all active उपदेश preparation before lopa retires that label,
    # including source annotations and the no-marker completion case.
    # Blocked proposals must not keep completion waiting indefinitely.
    survivors, _, _ = _resolve_blocks(kept)
    if any(
        _is_upadesha_rule(step) and step.sutra != "1.3.9" and step.before != step.after
        for step in survivors
    ):
        kept = hold(
            kept,
            tuple(step for step in kept if step.sutra == "1.3.9"),
            "Collect all इत् markers before लोप",
        )
    # Normalize the taught initial before building the णिजन्त stem.
    if any(step.sutra in {"6.1.64", "6.1.65"} for step in survivors):
        stem_rules = {"3.1.32", "7.3.36"}
        kept = hold(
            kept,
            tuple(step for step in kept if step.sutra in stem_rules),
            "6.1.64 and 6.1.65 · normalize initials before forming णिजन्त",
        )
    # Establish the सनाद्यन्त group and affix class before changing sounds.
    # This lets नुम् become part of the existing सनाद्यन्त group.
    if any(
        step.sutra
        in {
            "1.2.1",
            "1.2.2",
            "varttika.vyaceh-kutaditvam",
            "3.1.32",
            "3.4.113",
            "3.4.114",
        }
        for step in kept
    ):
        sound_rules = {
            "6.1.16",
            "6.1.58",
            "6.1.73",
            "6.1.75",
            "6.1.77",
            "6.1.78",
            "6.4.77",
            "6.4.82",
            "6.4.89",
            "6.4.92",
            "7.1.60",
            "7.1.61",
            "7.1.63",
            "7.1.64",
            "7.1.101",
            "7.2.114",
            "7.2.115",
            "7.2.116",
            "7.3.36",
            "7.3.84",
            "7.3.86",
        }
        kept = hold(
            kept,
            tuple(step for step in kept if step.sutra in sound_rules),
            "सनाद्यन्त grouping or affix classification first",
        )
    # Let सम्प्रसारण and its पूर्वरूप supply the vowel that receives तुक्.
    absorbed = {step.targets[1] for step in kept if step.sutra == "6.1.16"}
    tuk_deferred = tuple(
        step
        for step in kept
        if step.sutra in {"6.1.73", "6.1.75"} and absorbed.intersection(step.targets)
    )
    kept = hold(
        kept,
        tuk_deferred,
        "6.1.16 · establish the vowel before तुक्",
    )
    # Use the substitute धातु for affix classification, stem operations and इट्.
    if any(step.sutra in {"2.4.52", "2.4.53", "2.4.54", "2.4.56"} for step in kept):
        stem_rules = {
            "3.1.32",
            "3.1.93",
            "3.4.114",
            "6.1.77",
            "6.1.78",
            "6.4.48",
            "6.4.77",
            "6.4.82",
            "6.4.92",
            "7.1.101",
            "7.2.35",
            "7.2.114",
            "7.2.115",
            "7.2.116",
            "7.3.84",
            "7.3.86",
        }
        if any(step.sutra == "2.4.52" for step in kept):
            stem_rules.add("2.4.53")
        kept = hold(
            kept,
            tuple(step for step in kept if step.sutra in stem_rules),
            "धातु substitution first · recheck stem and इट्",
        )
    # Settle पुक्, इट् and अतो लोपः before choosing the vowels eligible for substitution.
    # Decide णिलोप only after any pending इट् is in place.
    # A prohibited इट् proposal must not defer गुण on an अनिट् root.
    active, existing_blocks, _ = _resolve_blocks(kept)
    prerequisites = {
        "7.3.36": "7.3.36 (+पुक्)",
        "7.2.35": "7.2.35 (+इट्)",
        "6.4.48": "6.4.48 (अ → ∅)",
    }
    pending_changes = dict.fromkeys(
        prerequisites[step.sutra] for step in active if step.sutra in prerequisites
    )
    if pending_changes:
        vowel_rules = {
            "6.1.58",
            "6.1.77",
            "6.1.78",
            "6.4.51",
            "6.4.77",
            "6.4.82",
            "6.4.89",
            "6.4.92",
            "7.1.60",
            "7.1.63",
            "7.1.64",
            "7.2.114",
            "7.2.115",
            "7.2.116",
            "7.3.84",
            "7.3.86",
        }
        kept = hold(
            kept,
            tuple(step for step in kept if step.sutra in vowel_rules),
            " + ".join(pending_changes) + " → recheck",
            existing_blocks,
        )
    # Resolve the taught final एच् before operations on the resulting junction.
    if any(step.sutra == "6.1.45" for step in kept):
        dependent_vowel_rules = {"6.1.77", "6.1.78", "7.2.115", "7.2.116", "7.3.36"}
        kept = hold(
            kept,
            tuple(step for step in kept if step.sutra in dependent_vowel_rules),
            "6.1.45 · resolve final एच् first",
        )
    # Establish the आ substitution or गुण/वृद्धि grade before resolving the vowel
    # junction. Kāśikā on 6.4.77 gives precedence to गुण/वृद्धि.
    active, _, _ = _resolve_blocks(kept)
    if any(
        step.sutra in {"6.1.50", "7.2.114", "7.2.115", "7.2.116", "7.3.84", "7.3.86"}
        for step in active
    ):
        junction_rules = {"6.1.77", "6.1.78", "6.4.77", "6.4.82"}
        kept = hold(
            kept,
            tuple(step for step in kept if step.sutra in junction_rules),
            "आ substitution or गुण/वृद्धि → recheck junction",
        )
    return kept, tuple(deferrals)


def _candidates(state: DerivationState, rules: tuple[Sutra, ...]) -> tuple[Step, ...]:
    return _propose(state, rules)[0]


def _resolve_blocks(
    candidates: tuple[Step, ...],
) -> tuple[tuple[Step, ...], tuple[BlockDecision, ...], tuple[Conflict, ...]]:
    remaining = {_key(step): step for step in candidates}
    survivors: list[Step] = []
    decisions: list[BlockDecision] = []
    while remaining:
        challenged = {target for step in remaining.values() for target in _blocks(step)}
        unchallenged = [key for key in remaining if key not in challenged]
        if not unchallenged:
            return (
                tuple(survivors),
                tuple(decisions),
                (
                    Conflict(
                        tuple(remaining.values()), "The documented blocks are circular."
                    ),
                ),
            )

        active = [remaining.pop(key) for key in unchallenged]
        survivors.extend(active)
        # A blocked candidate cannot exercise its own blocks.
        blocked_now = set()
        for blocker in active:
            for target in _blocks(blocker):
                if target in remaining:
                    decisions.append(
                        BlockDecision(blocker, remaining[target], target.explanation)
                    )
                    blocked_now.add(target)
        for target in blocked_now:
            remaining.pop(target)

    return tuple(survivors), tuple(decisions), ()


def _outcome_key(
    state: DerivationState, original: DerivationState
) -> tuple[object, ...]:
    """Compare grammatical results independently of new subgroup IDs and fact order."""
    original_refs = {group.ref for group in original.groups}
    new_groups = {
        group.ref: replace(group, ref=ElementRef(-1))
        for group in state.groups
        if group.ref not in original_refs
    }

    def canonical_ref(ref: ElementRef) -> ElementRef | VarnaGroup:
        return new_groups[ref] if ref in new_groups else ref

    return (
        state.tripadi_started,
        state.varnas,
        tuple(group for group in state.groups if group.ref in original_refs),
        frozenset(new_groups.values()),
        frozenset(
            (canonical_ref(fact.bearer), fact.name, fact.sutra)
            for fact in state.designations
        ),
        frozenset(
            (canonical_ref(link.base), canonical_ref(link.affix), link.base_final)
            for link in state.attachments
        ),
    )


def _unresolved_pairs(
    state: DerivationState, choices: tuple[Step, ...], rules: tuple[Sutra, ...]
) -> tuple[Conflict, ...]:
    if len(choices) < 2:
        return ()

    following: dict[BlockedApplication, dict[BlockedApplication, Step]] = {}
    for first in choices:
        survivors, _, conflicts = _resolve_blocks(_candidates(first.after, rules))
        following[_key(first)] = (
            {}
            if conflicts
            else {_key(step): step for step in survivors if step.before != step.after}
        )

    unresolved = []
    for first, second in combinations(choices, 2):
        first_key, second_key = _key(first), _key(second)
        then_second = following[first_key].get(second_key)
        then_first = following[second_key].get(first_key)
        if (
            then_second is None
            or then_first is None
            or _outcome_key(then_second.after, state)
            != _outcome_key(then_first.after, state)
        ):
            unresolved.append(
                Conflict(
                    (first, second),
                    "The applications do not commute and no precedence is established.",
                ),
            )
    return tuple(unresolved)


def derive(
    initial: DerivationState, rules: Iterable[Sutra] | None = None
) -> DerivationResult:
    """Resolve and re-evaluate until registered rules settle or a decision is needed."""
    installed = (
        (*SUTRAS.values(), *VARTTIKAS.values(), *SOURCE_RULES.values())
        if rules is None
        else tuple(rules)
    )
    # Use textual order only to display applications whose independence was checked.
    ordered = tuple(
        sorted(
            installed,
            key=lambda rule: (
                rule.chapter == 0,
                rule.chapter,
                rule.quarter,
                rule.number,
                rule.sutra_id,
            ),
        )
    )
    state = initial
    rounds: list[ResolutionRound] = []
    seen = set()
    while state not in seen:
        seen.add(state)
        candidates, deferrals = _propose(state, ordered)
        survivors, blocks, conflicts = _resolve_blocks(candidates)
        choices = tuple(step for step in survivors if step.before != step.after)
        conflicts = conflicts or _unresolved_pairs(state, choices, ordered)
        if conflicts:
            rounds.append(
                ResolutionRound(
                    state, candidates, blocks, conflicts=conflicts, deferrals=deferrals
                )
            )
            return DerivationResult(state, tuple(rounds), StopReason.UNRESOLVED)
        if not choices:
            rounds.append(
                ResolutionRound(state, candidates, blocks, deferrals=deferrals)
            )
            return DerivationResult(state, tuple(rounds), StopReason.SETTLED)

        selected = choices[0]
        rounds.append(
            ResolutionRound(state, candidates, blocks, selected, deferrals=deferrals)
        )
        state = selected.after

    return DerivationResult(state, tuple(rounds), StopReason.CYCLE)
