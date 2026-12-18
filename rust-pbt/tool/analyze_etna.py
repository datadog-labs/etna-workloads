#!/usr/bin/env python3
"""Detection-vs-count analysis over ~/pbt/state/*/bugs/*/etna-0.jsonl.

For each measured injection labelled a bug by triage, and each property run
(test, src, call): p = failing cases / cases run (etna mode, no stop at the
first failure). A property is attributed to the bug when it fails with the
injection and never fails on clean (two clean etna seeds). One run of n cases
catches it with chance 1-(1-p)^n; a bug's chance at a count assignment is
1 - prod over attributed properties of (1-p)^n.
"""
import json, math, sys, collections
from pathlib import Path

STATE = Path(sys.argv[1] if len(sys.argv) > 1 else Path.home() / "pbt" / "state")
TRIAGE = STATE.parent / "triage"
BUDGETS = [10, 100, 256, 1000, 10_000, 100_000]


def key(r):
    return (r["test"], r["src"], r["call"])


def load(p):
    out = []
    if p.exists():
        for l in p.read_text().splitlines():
            try:
                out.append(json.loads(l))
            except json.JSONDecodeError:
                pass
    return out


def significant(k, n, cn, cf, alpha=1e-3):
    """Is k failures in n injected cases above the clean rate (cf in cn)?
    One-sided Poisson tail at the clean rate's upper estimate."""
    if cn == 0:
        return k >= 3
    lam = n * (cf + 1) / cn
    # P(X >= k), X ~ Poisson(lam)
    term, cdf = math.exp(-lam), 0.0
    for i in range(k):
        cdf += term
        term *= lam / (i + 1)
    return 1 - cdf < alpha


def pdetect(p, n):
    if p <= 0:
        return 0.0
    if p >= 1:
        return 1.0
    return 1 - math.exp(n * math.log1p(-p))


def collect():
    rows = []
    for td in sorted(STATE.iterdir()):
        if not (td / "candidates.jsonl").exists():
            continue
        clean = collections.defaultdict(lambda: [0, 0])
        for s in (0, 1):
            for r in load(td / f"base-etna-{s}.jsonl"):
                clean[key(r)][0] += r["n"]
                clean[key(r)][1] += r["fails"]
        for line in open(td / "candidates.jsonl"):
            rec = json.loads(line)
            bd = td / "bugs" / rec["id"]
            g = json.loads((bd / "gate.json").read_text()) if (bd / "gate.json").exists() else None
            if not g or g.get("gate") not in ("ran", "timeout") or not (bd / "etna-0.done").exists():
                continue
            lp = TRIAGE / f"{td.name}__{rec['id']}.json"
            lab = json.loads(lp.read_text()) if lp.exists() else {}
            runs = load(bd / "etna-0.jsonl")
            props = []
            for r in runs:
                cn, cf = clean.get(key(r), (0, 0))
                if r["fails"] == 0 or r["n"] == 0 or not significant(r["fails"], r["n"], cn, cf):
                    continue
                p = r["fails"] / r["n"]
                props.append(dict(test=r["test"], fw=r["fw"], configured=r["configured"], n=r["n"], fails=r["fails"],
                                  p=p, first=(r["first_fails"] or [None])[0], p_cfg=pdetect(p, r["configured"]),
                                  stop=r["stop"], persisted_fails=r.get("persisted_fails", 0)))
            miss = lambda f: math.prod(1 - f(pp) for pp in props) if props else 1.0
            rows.append(dict(target=td.name, id=rec["id"], subject=rec["subject"], label=lab.get("kind"),
                             symptom=lab.get("symptom"), strict=bool(g.get("strict")), tier=g.get("tier", "verbatim"),
                             suite_failed=g.get("n_failed", 0), n_props=len({key(r) for r in runs}),
                             attributed=len(props), props=props,
                             p_cfg=1 - miss(lambda pp: pp["p_cfg"]),
                             p_budget={b: 1 - miss(lambda pp, b=b: pdetect(pp["p"], b)) for b in BUDGETS}))
    return rows


def cat(r):
    if not r["attributed"]:
        return "not caught by any property"
    if r["p_cfg"] >= 0.95:
        return "caught reliably at configured count"
    if r["p_cfg"] >= 0.05:
        return "caught sometimes at configured count"
    return "missed at configured count, caught with more"


def report(label, rows):
    print(f"\n== {label}: {len(rows)} measured")
    for k, v in collections.Counter(cat(r) for r in rows).most_common():
        print(f"  {k}: {v}")
    pbt = [r for r in rows if r["attributed"]]
    if pbt:
        low = [r for r in pbt if r["p_cfg"] < 0.95]
        print(f"  property-catchable: {len(pbt)}; not reliably caught at configured count: {len(low)}")
        print("  mean chance a property-catchable bug is caught in one suite run:")
        for b in BUDGETS:
            print(f"    every property at {b:>7}: {sum(r['p_budget'][b] for r in pbt)/len(pbt):.2f}")
        print(f"    as configured:            {sum(r['p_cfg'] for r in pbt)/len(pbt):.2f}")
        for r in sorted(pbt, key=lambda r: r["p_cfg"]):
            best = max(r["props"], key=lambda pp: pp["p"])
            print(f"    {r['target']:>17} {r['id']} p_cfg={r['p_cfg']:.2f} best: {best['test'][-45:]} cfg={best['configured']} p={best['p']:.2e} | {r['subject'][:50]}")


if __name__ == "__main__":
    rows = collect()
    report("all measured injections", rows)
    report("triaged bugs", [r for r in rows if r["label"] == "bug"])
    report("strict bugs", [r for r in rows if r["strict"] and r["label"] == "bug"])
    Path("etna-analysis.json").write_text(json.dumps(rows, indent=1))
