#!/usr/bin/env python3
"""Label fix commits (bug fix or not) with Claude Sonnet.

  triage.py prompts <state_dir> <out_dir>   (build host) write one prompt per candidate
  triage.py run <out_dir>                   (any host with the claude CLI) claude -p per prompt, 4 at a time
"""
import json, subprocess, sys, os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

PROMPT = """You are labelling commits from the Rust project {target} for a dataset of historical bugs.
Read the commit and answer with ONE JSON object and nothing else:
{{"kind": "bug" | "feature" | "refactor" | "performance" | "build" | "test" | "docs",
  "symptom": "wrong_result" | "panic" | "crash_or_ub" | "hang" | "error_handling" | "api" | "other" | "none",
  "observable": true | false,
  "summary": "<one sentence: what behaviour was wrong before this commit>"}}
"bug" means the code before the commit behaved incorrectly at run time (wrong output, panic, UB, hang,
wrong error) and this commit corrects it. Compile fixes, lints, CI, platform build fixes, docs,
API additions and refactors are not bugs. "observable" is true when a test calling the public or
crate-internal API could see the difference.

Commit {sha}
{message}

Diff (truncated):
{diff}
"""


REACH = None


def prompts(state, out, statuses=("injected", "no_apply", "apply_conflict"), need_oracle=False):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for td in sorted(Path(state).iterdir()):
        cf = td / "candidates.jsonl"
        if not cf.exists():
            continue
        src = Path.home() / "pbt" / "src" / td.name
        reach = json.loads((td / "reach.json").read_text()) if (td / "reach.json").exists() else None
        for line in open(cf):
            r = json.loads(line)
            if r["status"] not in statuses or (need_oracle and not r.get("oracle_names")):
                continue
            if REACH and (reach is None or reach.get(r["id"], {}).get("level") not in REACH):
                continue
            p = out / f"{td.name}__{r['id']}.prompt"
            if p.exists():
                continue
            msg = subprocess.run(["git", "-C", str(src), "log", "-1", "--format=%B", r["sha"]], capture_output=True, text=True).stdout
            diff = subprocess.run(["git", "-C", str(src), "show", "--format=", "--stat", "-p", r["sha"], "--", "*.rs"], capture_output=True, text=True).stdout
            p.write_text(PROMPT.format(target=td.name, sha=r["sha"], message=msg.strip()[:3000], diff=diff[:14000]))


def run_one(p):
    o = p.with_suffix(".json")
    if o.exists():
        return
    r = subprocess.run([os.environ.get("CLAUDE_BIN", "claude"), "-p", "--model", "sonnet", "--output-format", "json"], input=p.read_text(),
                       capture_output=True, text=True, timeout=300)
    try:
        env = json.loads(r.stdout)
        txt = env.get("result", "")
        s, e = txt.find("{"), txt.rfind("}")
        lab = json.loads(txt[s:e + 1])
        lab["cost_usd"] = env.get("total_cost_usd")
        o.write_text(json.dumps(lab))
    except Exception as ex:
        (p.with_suffix(".err")).write_text(r.stdout[-2000:] + r.stderr[-2000:] + str(ex))


def run(out, budget=None):
    done = [json.loads(p.read_text()) for p in Path(out).glob("*.json")]
    spent = sum(l.get("cost_usd") or 0 for l in done)
    ps = sorted(p for p in Path(out).glob("*.prompt") if not p.with_suffix(".json").exists())
    if budget is not None:
        ps = ps[:max(0, int((budget - spent) / 0.07))]
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(run_one, ps))
    labs = [json.loads(p.read_text()) for p in Path(out).glob("*.json")]
    print(len(ps), "prompts,", len(labs), "labelled, cost $%.2f" % sum(l.get("cost_usd") or 0 for l in labs))


if __name__ == "__main__":
    if sys.argv[1] == "prompts":
        st = tuple(sys.argv[4].split(",")) if len(sys.argv) > 4 else ("injected", "no_apply", "apply_conflict")
        if "--reach" in sys.argv:
            REACH = sys.argv[sys.argv.index("--reach") + 1].split(",")
        prompts(sys.argv[2], sys.argv[3], st, need_oracle="--oracle" in sys.argv)
    else:
        run(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else None)
