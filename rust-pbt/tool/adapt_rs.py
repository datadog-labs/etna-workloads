#!/usr/bin/env python3
"""Adapted tier for Rust crates: a Claude agent (Sonnet) re-expresses a fix's
bug on the target release when the verbatim reversal does not apply.

  adapt_rs.py run <target> [--limit K] [--ids a,b] [-j N]
  adapt_rs.py _check <workdir>      (called by check.sh)

Per candidate: ~/pbt/adapt/<target>/<id>/ with TASK.md, fix.patch,
oracle.json, check.sh and tree/ (a copy of the release worktree). The harness
never trusts the agent: it takes `git diff` of tree/ restricted to
implementation files and writes it as injection.patch for the normal gate.
Only candidates labelled kind=bug by triage, with an oracle, are tried.
Spend is capped by ETNA_ADAPT_BUDGET (USD, default 100) across all targets.
"""
import json, os, re, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import etna as E  # noqa

ADAPT = E.HOME / "adapt"
LEDGER = ADAPT / "spend.jsonl"
BUDGET = float(os.environ.get("ETNA_ADAPT_BUDGET", "100"))
MODEL = os.environ.get("ETNA_ADAPT_MODEL", "sonnet")
DENY_EXTRA = [p for p in os.environ.get("ETNA_SANDBOX_DENY", "").split(":") if p]  # site-specific secrets
AGENT_TIMEOUT = int(os.environ.get("ETNA_AGENT_TIMEOUT", "2400"))

TASK = """\
# Task: reintroduce a historical {name} bug into {name} {tag}

You are building a benchmark of realistic bugs for evaluating testing tools.
Each entry is a historical bug of the Rust crate {name}, re-injected into the
release {tag} so tools can be evaluated on it.

`fix.patch` is the upstream commit that fixed the bug ({date}). Its
implementation hunks no longer apply to {tag}: the code has moved or been
rewritten since.

`tree/` is the source of {name} {tag}. Change implementation code in `tree/`
(not tests, not `#[cfg(test)]` modules, not Cargo.toml or build files) so the
bug the fix corrected is present again, as the fix's author would recognise it:

1. Understand the bug: read the commit message, the implementation hunks and
   the tests the fix added (oracle.json lists their names). Find where that
   logic lives in {tag}.
2. Re-express the pre-fix behaviour in today's code with the smallest change
   that restores what the fix removed (an omitted check, a wrong condition,
   the old computation). Every changed line must trace to a hunk of the fix.
3. Do NOT invent a different bug, add unrelated faults, or make the change
   conditional on test names or test data. Do not edit tests.
4. Run `./check.sh`: it builds the crate's tests and runs the oracle tests.
   Success means at least one oracle test fails. A build can take minutes.

When done, write `RATIONALE.md`: for each changed hunk, the fix hunk it
reverses and why it is equivalent; then the oracle tests that fail. If the
bug cannot exist in {tag} in a recognisable form, write `GIVEUP.md` with the
reason and leave `tree/` unchanged.
"""

CHECK = """#!/bin/bash
cd "$(dirname "$0")"
exec python3 {tool}/adapt_rs.py _check "$PWD"
"""


def spent():
    if not LEDGER.exists():
        return 0.0
    return sum(json.loads(l).get("cost", 0) or 0 for l in open(LEDGER))


def labels(target):
    d = E.HOME / "triage"
    out = {}
    for p in d.glob(f"{target}__*.json"):
        out[p.stem.split("__", 1)[1]] = json.loads(p.read_text())
    return out


def _check(work):
    work = Path(work)
    meta = json.loads((work / "meta.json").read_text())
    t = E.T(meta["target"])
    pkg = work / "tree" / t.meta.get("subdir", "")
    env = t.env()
    env["CARGO_TARGET_DIR"] = str(work / "target")
    rc, out = E.sh(t.cargo("test", "--no-run"), cwd=pkg, env=env, timeout=3600)
    if rc != 0:
        print("BUILD FAILED\n" + "\n".join(l for l in out.splitlines() if l.startswith(("error", " -->", "  |")))[-6000:])
        return
    rc, out = E.sh(t.cargo("test", "--no-fail-fast"), cwd=pkg, env=env, timeout=E.SUITE_TIMEOUT)
    res = E.parse_results(out)
    names = set(json.loads((work / "oracle.json").read_text()))
    hit = {k: v for k, v in res.items() if k.rsplit("::", 1)[-1] in names}
    failed = [k for k, v in hit.items() if v == "FAILED"]
    print(f"oracle tests found: {len(hit)}; FAILED: {len(failed)}")
    for k in failed:
        print("  FAILED", k)
    for k, v in hit.items():
        if v != "FAILED":
            print("  ", v, k)
    other = [k for k, v in res.items() if v == "FAILED" and k not in hit]
    print(f"other failing tests: {len(other)}")
    print(out[-3000:] if failed else "")


def prepare(t, rec):
    work = ADAPT / t.name / rec["id"]
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", str(t.src), str(work / "tree")], check=True)
    subprocess.run(["git", "-C", str(work / "tree"), "checkout", "-q", t.meta["sha"]], check=True)
    shutil.copy(t.st / "Cargo.lock", work / "tree" / t.meta.get("subdir", "") / "Cargo.lock")
    fix = subprocess.run(["git", "-C", str(t.src), "show", "--format=commit %H%nDate: %cs%n%n%B", rec["sha"]],
                         capture_output=True, text=True).stdout
    (work / "fix.patch").write_text(fix)
    (work / "oracle.json").write_text(json.dumps(rec["oracle_names"]))
    (work / "meta.json").write_text(json.dumps(dict(target=t.name, id=rec["id"], sha=rec["sha"])))
    (work / "TASK.md").write_text(TASK.format(name=t.name, tag=t.meta["tag"], date=rec["date"]))
    (work / "check.sh").write_text(CHECK.format(tool=Path(__file__).parent))
    os.chmod(work / "check.sh", 0o755)
    home = str(Path.home())
    settings = {
        "sandbox": {"enabled": True, "autoAllowBashIfSandboxed": True, "allowUnsandboxedCommands": False,
                    "filesystem": {"allowWrite": [str(work), "/tmp", home + "/.cargo"],
                                   "denyRead": ["~/.ssh", "~/.aws", "~/.config", "~/.gitconfig",
                                                "~/.git-credentials"] + DENY_EXTRA},
                    "network": {"allowedDomains": [], "strictAllowlist": True,
                                "allowAllUnixSockets": True, "allowLocalBinding": True}},
        "permissions": {"allow": ["Bash", "Read", "Edit", "Write", "Glob", "Grep"],
                        "deny": ["WebFetch", "WebSearch"]}}
    (work / "settings.json").write_text(json.dumps(settings, indent=1))
    return work


def impl_patch(tree):
    files = subprocess.run(["git", "-C", str(tree), "diff", "--name-only", "--", "*.rs"],
                           capture_output=True, text=True).stdout.split()
    files = [f for f in files if not E.TEST_FILE.search(f)]
    if not files:
        return ""
    return subprocess.run(["git", "-C", str(tree), "diff", "--no-color", "--", *files],
                          capture_output=True, text=True).stdout


def run_agent(t, rec):
    work = prepare(t, rec)
    t0 = time.time()
    r = subprocess.run([os.path.expanduser("~/.local/bin/claude"), "-p",
                        "Read TASK.md and do the task it describes.", "--model", MODEL,
                        "--settings", str(work / "settings.json"), "--output-format", "json", "--max-turns", "80"],
                       cwd=work, capture_output=True, text=True, timeout=AGENT_TIMEOUT + 60)
    try:
        envl = json.loads(r.stdout)
    except Exception:
        envl = {"raw": r.stdout[-2000:], "err": r.stderr[-2000:]}
    cost = envl.get("total_cost_usd") or 0
    with open(LEDGER, "a") as f:
        f.write(json.dumps(dict(target=t.name, id=rec["id"], cost=cost, s=round(time.time() - t0))) + "\n")
    (work / "agent.json").write_text(json.dumps(envl)[:200000])
    tree = work / "tree"
    patch = impl_patch(tree)
    bd = t.st / "bugs" / rec["id"]
    bd.mkdir(parents=True, exist_ok=True)
    res = dict(id=rec["id"], cost=cost, giveup=(work / "GIVEUP.md").exists(), has_rationale=(work / "RATIONALE.md").exists())
    if patch.strip() and not res["giveup"]:
        (bd / "injection.patch").write_text(patch)
        for f in ("RATIONALE.md",):
            if (work / f).exists():
                shutil.copy(work / f, bd / f)
        res["status"] = "adapted"
    else:
        res["status"] = "adapt_giveup" if res["giveup"] else "adapt_empty"
    (bd / "adapt.json").write_text(json.dumps(res))
    shutil.rmtree(work / "target", ignore_errors=True)
    print(t.name, rec["id"], res["status"], f"${cost:.2f}", flush=True)
    return res


def run(target, limit=None, ids=None, jobs=2):
    t = T = E.T(target)
    labs = labels(target)
    cands = [json.loads(l) for l in open(t.st / "candidates.jsonl")]
    todo = []
    for r in cands:
        r["oracle_names"] = [n for n in r.get("oracle_names", []) if n != "main"]
        if r["status"] not in ("no_apply", "apply_conflict") or not r.get("oracle_names"):
            continue
        reach = (json.loads((t.st / "reach.json").read_text()) if (t.st / "reach.json").exists() else {})
        if reach.get(r["id"], {}).get("level") not in os.environ.get("ETNA_ADAPT_REACH", "fn").split(","):
            continue
        if ids and r["id"] not in ids:
            continue
        lab = labs.get(r["id"])
        if not lab or lab.get("kind") != "bug" or not lab.get("observable", True):
            continue
        if (t.st / "bugs" / r["id"] / "adapt.json").exists():
            continue
        todo.append(r)
    todo = todo[:limit] if limit else todo
    print(target, "adapt candidates:", len(todo), "spent so far $%.2f" % spent())

    def one(r):
        if spent() >= BUDGET:
            return None
        try:
            return run_agent(t, r)
        except Exception as ex:
            print(target, r["id"], "error", ex)
    with ThreadPoolExecutor(jobs) as ex:
        list(ex.map(one, todo))


def main():
    if sys.argv[1] == "_regen":  # rewrite injection.patch of adapted bugs from their work trees
        for w in sorted(ADAPT.glob("*/*/tree")):
            t, bid = w.parent.parent.name, w.parent.name
            bd = E.STATE / t / "bugs" / bid
            if (bd / "adapt.json").exists() and json.loads((bd / "adapt.json").read_text())["status"] == "adapted":
                p = impl_patch(w)
                if p.strip():
                    (bd / "injection.patch").write_text(p)
                    if not (bd / "gate.json").exists() or json.loads((bd / "gate.json").read_text()).get("gate") == "apply_fail":
                        (bd / "gate.json").unlink(missing_ok=True)
        return
    if sys.argv[1] == "_check":
        _check(sys.argv[2])
        return
    a = sys.argv[1:]
    target = a[1]
    limit = int(a[a.index("--limit") + 1]) if "--limit" in a else None
    ids = a[a.index("--ids") + 1].split(",") if "--ids" in a else None
    jobs = int(a[a.index("-j") + 1]) if "-j" in a else 2
    ADAPT.mkdir(parents=True, exist_ok=True)
    run(target, limit, ids, jobs)


if __name__ == "__main__":
    main()
