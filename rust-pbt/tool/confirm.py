#!/usr/bin/env python3
"""Second, independent oracle run for workload candidates.

A candidate is a strict bug labelled kind=bug, verbatim or adapted with a
holding anchor. Confirmation: its oracle tests (the fix-added tests that
failed at the gate) pass on clean twice (the baseline run plus one more) and
fail again with the injection.

  confirm.py run <target>   -> state/<target>/bugs/<id>/confirm.json
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import etna as E  # noqa


def candidates(t):
    out = []
    for line in open(t.st / "candidates.jsonl"):
        rec = json.loads(line)
        bd = t.st / "bugs" / rec["id"]
        g = E.jload(bd / "gate.json")
        if not g or not g.get("strict"):
            continue
        lab = E.jload(E.HOME / "triage" / f"{t.name}__{rec['id']}.json", {})
        if lab.get("kind") != "bug":
            continue
        if g.get("tier") == "adapted":
            a = E.jload(bd / "anchor.json", {})
            if a.get("anchor") != "holds":
                continue
        out.append((rec, g, lab))
    return out


def oracle_run(t, names, log):
    flt = " ".join(f"'{n.rsplit('::', 1)[-1]}'" for n in sorted(names))
    rc, out = E.sh(t.cargo("test", "--no-fail-fast") + " -- " + flt, cwd=t.pkg, env=t.env(), timeout=E.SUITE_TIMEOUT, log=log)
    res = E.parse_results(out)
    return {k: res.get(k) for k in names}


def run(name):
    t = E.T(name)
    cands = candidates(t)
    allnames = sorted({k for _, g, _ in cands for k in g["oracle_failed"]})
    if not cands:
        print(name, "no candidates")
        return
    t.reset()
    clean = oracle_run(t, allnames, t.st / "confirm-clean.log")
    for rec, g, lab in cands:
        bd = t.st / "bugs" / rec["id"]
        if (bd / "confirm.json").exists():
            continue
        t.reset()
        E.subprocess.run(["git", "-C", str(t.tree), "apply", str(bd / "injection.patch")], check=True)
        inj = oracle_run(t, g["oracle_failed"], bd / "confirm.log")
        names = g["oracle_failed"]
        ok = [n for n in names if clean.get(n) == "ok" and inj.get(n) == "FAILED"]
        res = dict(id=rec["id"], confirmed=bool(ok), oracle=ok,
                   clean={n: clean.get(n) for n in names}, injected={n: inj.get(n) for n in names})
        E.jdump(bd / "confirm.json", res)
        print(name, rec["id"], "confirmed" if ok else "NOT confirmed", flush=True)
    t.reset()


if __name__ == "__main__":
    run(sys.argv[2])
