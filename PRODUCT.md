# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Primarily Sanskrit learners; also Sanskrit researchers and developers working on
derivation tools. Their specific workflows and learning goals are not yet
defined.

## Product Purpose

The intended product is a Sanskrit derivation tool and engine, with a web app as
its user-facing surface. Success criteria beyond serving these audiences are
still open.

## Positioning

The intended differentiator is undecided. The current implementation represents
derivations as explicit rule traces and can surface blocked or unresolved rule
applications; whether this is the product's core position remains to be
confirmed.

## Operating Context

The current codebase is a Python package (Python 3.11+) with a narrow worked
derivation example, tests, and a Streamlit web interface for selecting a dhātu
and exploring the engine's result.

## Capabilities and Constraints

- The engine currently registers rules concentrated in Aṣṭādhyāyī 1.3 and one
  vārttika; it is not a complete Sanskrit grammar.
- The worked example derives अन्वय from अनु + इण् for two senses.
- The Dhātupāṭha catalogue supports lookup by catalogue ID, listed root, or
  aupadeśika form.
- The user requires grammatical rigor and source provenance.
- Broader rule coverage and detailed success criteria are undecided.

## Evidence on Hand

- `data/dhatupatha.json` is a Dhātupāṭha snapshot from Ashtadhyayi.com. Its
  source and the cross-edition svara comparison are documented in
  `data/README.md`.
- `tests/anvaya_example.py` contains the worked derivation; regression coverage
  is in `tests/test_anvaya.py`.
- Declarative rule-engine cases and expected traces are in `tests/cases/`.
- `app.py` provides a basic web interface; no user research is recorded in the
  repository.

## Product Principles

- Preserve grammatical rigor.
- Keep source provenance available for linguistic data and derivation claims.
- Make derivation steps and rule competition inspectable.
- State coverage limits and unresolved decisions rather than implying complete
  grammatical coverage.
