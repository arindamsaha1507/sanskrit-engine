"""Typed schema and YAML loader for worked derivation cases."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from yaml import safe_load

from pratyaya import Pratyaya


@dataclass(frozen=True, slots=True)
class RootInput:
    dhatupatha_index: str


@dataclass(frozen=True, slots=True)
class Target:
    """Identify an input group, its वर्णs, or a subgroup formed from those वर्णs."""

    group: int
    positions: tuple[int, ...] = ()
    subgroup: bool = False


@dataclass(frozen=True, slots=True)
class ExpectedStep:
    rule: str
    targets: tuple[Target, ...]
    designation: str | None = None


@dataclass(frozen=True, slots=True)
class ExpectedBlock:
    blocker: str
    rule: str
    target: Target


@dataclass(frozen=True, slots=True)
class DerivationCase:
    name: str
    initial_forms: tuple[RootInput | Pratyaya | str, ...]
    expected_steps: tuple[ExpectedStep, ...]
    visible_varnas: tuple[str, ...]
    expected_blocks: tuple[ExpectedBlock, ...] = ()


def _initial_form(item: str | dict[str, Any]) -> RootInput | Pratyaya | str:
    if isinstance(item, str):
        return item
    if "dhatu" in item:
        return RootInput(item["dhatu"])
    return Pratyaya(
        item["pratyaya"],
        item["introduced_by"],
        vibhakti=item.get("vibhakti"),
        taddhita=item.get("taddhita"),
    )


def _target(item: dict[str, Any]) -> Target:
    return Target(
        item["group"],
        tuple(item.get("positions", ())),
        subgroup=item.get("subgroup", False),
    )


def load_cases(
    directory: Path = Path(__file__).with_name("cases"),
) -> tuple[DerivationCase, ...]:
    """Read every YAML fixture in the case directory."""
    cases = []
    for path in sorted((*directory.glob("*.yaml"), *directory.glob("*.yml"))):
        with path.open(encoding="utf-8") as file:
            entries = safe_load(file)
        if not isinstance(entries, list):
            raise ValueError(f"{path}: expected a list of derivation cases.")
        for item in entries:
            cases.append(
                DerivationCase(
                    name=item["name"],
                    initial_forms=tuple(
                        _initial_form(form) for form in item["initial_forms"]
                    ),
                    expected_steps=tuple(
                        ExpectedStep(
                            step["rule"],
                            tuple(
                                _target(t)
                                for t in (
                                    step["targets"]
                                    if "targets" in step
                                    else [step["target"]]
                                )
                            ),
                            step.get("designation"),
                        )
                        for step in item["expected_steps"]
                    ),
                    visible_varnas=tuple(item["visible_varnas"]),
                    expected_blocks=tuple(
                        ExpectedBlock(
                            block["blocker"], block["rule"], _target(block["target"])
                        )
                        for block in item.get("expected_blocks", ())
                    ),
                )
            )
    if not cases:
        raise ValueError(f"No derivation cases found in {directory}.")
    return tuple(cases)
