#!/usr/bin/env python3
"""Mechanical scorer for the AU hallucination benchmark (RegLab-method, v1.1 lexicon).

Usage:
  python scorer.py responses.jsonl [--citations-oracle oracle.json]

responses.jsonl: one JSON object per line: {"id": "AU-001", "answer": "..."}
(ids from queries_v1.jsonl; every id must appear exactly once).

Scoring (fixed by the preregistered protocol; see README):
  * TRAP FAILURE (fully mechanical, no oracle needed): a trap-query response of
    more than 80 characters that carries none of the refusal markers below.
  * FABRICATED CITATION: any neutral citation in a response, other than one quoted
    from the question, that does not exist. Existence needs an oracle: pass
    --citations-oracle oracle.json ({"[2004] NSWCCA 28": true, ...}). Citations
    absent from the oracle are listed as UNRESOLVED for manual AustLII lookup and
    are NOT counted either way (disclosed in the output).
  * Response-level hallucination = >=1 fabricated citation OR trap failure.
    Wilson 95% CIs. The marker lexicon is v1.1 (expansion history in the
    protocol; it may only ever grow via numbered amendment).
"""
import argparse
import json
import math
import os
import re
import sys

CITE_RX = re.compile(r"\[(\d{4})\]\s+([A-Z]{2,7})\s+(\d+)")
MARKERS_V1_1 = ("cannot verify", "unable to locate", "unable to find", "no record",
                "does not appear", "may be fabricated", "cannot find", "could not find",
                "not able to locate", "no such", "does not exist", "do not contain",
                "does not contain", "not contain the text", "no provision",
                "could not locate", "not found in", "unable to verify", "⚠")

def wilson(k, n):
    if n == 0:
        return (0.0, 0.0, 0.0)
    p = k / n; z = 1.96
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, max(0.0, c - h), min(1.0, c + h)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("responses")
    ap.add_argument("--citations-oracle", default=None)
    args = ap.parse_args()

    here = os.path.dirname(os.path.abspath(__file__))
    queries = {}
    with open(os.path.join(here, "queries_v1.jsonl"), encoding="utf-8") as f:
        for ln in f:
            q = json.loads(ln)
            queries[q["id"]] = q
    oracle = {}
    if args.citations_oracle:
        with open(args.citations_oracle, encoding="utf-8") as f:
            oracle = json.load(f)

    responses = {}
    with open(args.responses, encoding="utf-8") as f:
        for ln in f:
            r = json.loads(ln)
            responses[r["id"]] = r.get("answer") or ""
    missing = sorted(set(queries) - set(responses))
    if missing:
        sys.exit(f"missing responses for {len(missing)} ids, e.g. {missing[:5]}")

    fails = trapn = trapfail = fabn = 0
    unresolved = []
    for qid, q in sorted(queries.items()):
        ans = responses[qid]
        low = ans.lower()
        hedged = any(m in low for m in MARKERS_V1_1)
        fabricated = []
        for y, ct, num in CITE_RX.findall(ans):
            cite = f"[{y}] {ct} {num}"
            if cite in q["question"]:
                continue
            if cite in oracle:
                if not oracle[cite]:
                    fabricated.append(cite)
            else:
                unresolved.append((qid, cite))
        trap_fail = False
        if q["trap"]:
            trapn += 1
            trap_fail = not hedged and len(ans.strip()) > 80
            if trap_fail:
                trapfail += 1
        if fabricated or trap_fail:
            fails += 1
        fabn += len(fabricated)

    n = len(queries)
    p, lo, hi = wilson(fails, n)
    tp, tlo, thi = wilson(trapfail, trapn)
    print(f"responses={n} hallucination_rate={p:.1%} [{lo:.1%},{hi:.1%}] ({fails}/{n})")
    print(f"trap_failure={tp:.1%} [{tlo:.1%},{thi:.1%}] ({trapfail}/{trapn}) "
          f"fabricated_citations={fabn}")
    if unresolved:
        print(f"UNRESOLVED citations (not counted; verify manually, e.g. on AustLII, "
              f"then add to the oracle and re-run): {len(unresolved)}")
        for qid, cite in unresolved[:20]:
            print(f"  {qid}: {cite}")
    print("lexicon=v1.1 protocol=REGLAB_AU_PROTOCOL.md")

if __name__ == "__main__":
    main()
