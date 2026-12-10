"""Explicit nominal inputs, distinct from unclassified spellings and dhātus."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Pratipadika:
    aupadeshika: str
    # The caller supplies the conventional verbal use of the named base.
    # Plain nominal use does not request a denominative derivation.
    dhatvartha: bool = False
