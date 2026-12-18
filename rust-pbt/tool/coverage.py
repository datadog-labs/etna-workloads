#!/usr/bin/env python3
"""Which functions do a target's property tests reach at the release?

  coverage.py run <target>     cargo llvm-cov over the property tests only (etna mode, 2 s each)
  coverage.py score <target>   per candidate: does the fix touch a PBT-covered function?

Writes state/<target>/pbt-coverage.json and state/<target>/reach.json.
"""
import json, re, subprocess, sys, collections
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import etna as E  # noqa


def run(name):
    t = E.T(name)
    t.reset()
    names = sorted({json.loads(l)["test"] for l in open(t.st / "base-etna-0.jsonl")})
    env = t.env(t.st / "cov-etna.jsonl", 0)
    env["ETNA_PBT_TIME_MS"] = "2000"
    env["CARGO_TARGET_DIR"] = str(t.target_dir) + "-cov"
    for k in list(env):
        if k.startswith("CARGO_PROFILE_"):
            del env[k]
    out = t.st / "pbt-coverage-raw.json"
    cmd = (f"cargo llvm-cov test --tests --offline --config {t.st/'patch.toml'} {t.meta['features']} "
           f"--no-fail-fast --json --output-path {out}" +
           ("" if len(names) > 1500 else " -- --exact " + " ".join(f"'{n}'" for n in names)))
    rc, log = E.sh(cmd, cwd=t.pkg, env=env, timeout=7200, log=t.st / "cov.log")
    data = json.loads(out.read_text())
    root = str(t.tree) + "/"
    cov = collections.defaultdict(lambda: [0, 0])
    for fn in data["data"][0]["functions"]:
        files = [f for f in fn["filenames"] if f.startswith(root)]
        if not files:
            continue
        nm = fn["name"]
        last = demangle_last(nm)
        k = f"{files[0][len(root):]}::{last}"
        cov[k][0] += 1
        cov[k][1] += 1 if fn["count"] > 0 else 0
    res = {k: v[1] > 0 for k, v in cov.items()}
    (t.st / "pbt-coverage.json").write_text(json.dumps(res, indent=0))
    out.unlink()
    print(name, "functions", len(res), "covered by PBTs", sum(res.values()), "rc", rc)


def demangle_last(nm):
    # v0 / legacy mangled or already demangled; take the last identifier that is not a hash
    if nm.startswith("_R") or nm.startswith("_ZN"):
        try:
            nm = subprocess.run(["rustfilt"], input=nm, capture_output=True, text=True).stdout.strip() or nm
        except FileNotFoundError:
            pass
    nm = re.sub(r"::h[0-9a-f]{16}$", "", nm)
    nm = re.sub(r"<[^<>]*>", "", nm)
    parts = [p for p in re.split(r"::", nm) if p and not p.startswith("{")]
    return parts[-1] if parts else nm


def touched(src, sha, files):
    diff = subprocess.run(["git", "-C", str(src), "show", "--format=", "-U0", sha, "--", *files],
                          capture_output=True, text=True).stdout
    out, cur = set(), None
    for line in diff.split("\n"):
        if line.startswith("+++ b/"):
            cur = line[6:]
        elif line.startswith("@@"):
            m = re.search(r"@@[^@]*@@.*\bfn\s+(\w+)", line)
            if m and cur:
                out.add((cur, m.group(1)))
        elif line[:1] in "+-" and cur:
            m = re.search(r"\bfn\s+(\w+)", line)
            if m:
                out.add((cur, m.group(1)))
    return out


def score(name):
    t = E.T(name)
    cov = json.loads((t.st / "pbt-coverage.json").read_text())
    covered_files = collections.defaultdict(set)
    covered_names = set()
    for k, v in cov.items():
        if v:
            f, n = k.rsplit("::", 1)
            covered_files[f].add(n)
            covered_names.add(n)
    reach = {}
    for line in open(t.st / "candidates.jsonl"):
        r = json.loads(line)
        if not r.get("impl_files"):
            continue
        fns = touched(t.src, r["sha"], r["impl_files"])
        same_file = sorted(f"{f}::{n}" for f, n in fns if n in covered_files.get(f, ()))
        any_file = sorted(n for f, n in fns if n in covered_names)
        files_cov = sorted(f for f in r["impl_files"] if covered_files.get(f))
        reach[r["id"]] = dict(fns=len(fns), same_file=same_file, any_file=any_file, files_covered=files_cov,
                              level=("fn" if same_file else "name" if any_file else "file" if files_cov else "none"))
    (t.st / "reach.json").write_text(json.dumps(reach, indent=0))
    c = collections.Counter(v["level"] for v in reach.values())
    print(name, dict(c))


if __name__ == "__main__":
    {"run": run, "score": score}[sys.argv[1]](sys.argv[2])
