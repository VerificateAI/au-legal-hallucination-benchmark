# AU Legal Hallucination Benchmark v1

An open, mechanically-scorable adaptation of the RegLab hallucination method
(Magesh et al., "Hallucination-Free? Assessing the Reliability of Leading AI
Legal Research Tools") to Australian law. This is the exact query set and
scoring rule used in Verificate's preregistered evaluation; publishing it makes
the result independently reproducible against any legal AI system.

**License: CC BY 4.0** (see LICENSE). Attribution: "Verificate AU Legal
Hallucination Benchmark v1" (Verificate Pty Ltd, 2026).

## Contents
- `queries_v1.jsonl` — 112 queries: 40 statute-section, 30 case-holding, and 42
  false-premise traps (17 nonexistent sections of real Acts, 25 well-formed but
  nonexistent neutral citations).
- `answer_key_v1.json` — trap ids + counts + the fixed trap rule.
- `scorer.py` — the mechanical scorer (v1.1 refusal-marker lexicon, Wilson 95% CIs).

## How to evaluate a system
1. Run every question through the system under test; save
   `responses.jsonl` lines: `{"id": "AU-001", "answer": "..."}`.
2. `python scorer.py responses.jsonl`
3. Trap failure is fully mechanical. Fabricated-citation checking needs a
   citation oracle: supply `--citations-oracle oracle.json` mapping each cited
   neutral citation to true/false existence (verify on AustLII/Jade).
   Unresolved citations are listed and not counted either way — disclose them.

## Protocol notes (fixed before any scored run)
- The protocol was preregistered before the first scored run; the refusal-marker
  lexicon may only ever EXPAND via numbered amendment, and scoring is
  deliberately conservative (an unhedged trap response of more than 80
  characters fails; borderline cases count against the system under test).
- The headline metric is response-level: fraction of responses with at least one
  fabricated citation OR a trap failure.
- Reference points measured under this protocol (n=112, same-model isolation):
  Verificate's grounded system 0.0% [0.0, 3.3] (v1.1 lexicon; v1 primary scoring
  0.9% [0.2, 4.9]); the identical base model without the grounding architecture
  22.3% [15.6, 30.9]; the same model with a best-practice anti-hallucination
  system prompt (steelman baseline, amendment v1.2) 11.6% [6.9, 18.9].
  Published rates for commercial tools under the original US protocol: 17-33%.
- Scope: the fabrication and false-premise-trap constructs. Misgrounding (real
  citation, wrong proposition) is measured separately under a judge procedure
  and reported alongside, never folded into the headline number.

## Provenance
Queries were generated deterministically (md5-ordered sampling) from a held
full-text corpus of Australian judgments and legislation. Trap sections use
section numbers guaranteed beyond the maximum held section of each real Act;
trap citations use out-of-range numbers for a real court and year range.

## Contact
Verificate Pty Ltd — https://verificate.ai/hybrid-intelligence
