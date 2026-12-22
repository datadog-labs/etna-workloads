#!/usr/bin/env python3
"""Rust PBT test-count study: mine historical fixes, inject them onto a fixed
release, and measure how the repo's own property tests detect them.

  etna.py setup   <target> <tag>   worktree, lockfile, etna runners, features, baselines
  etna.py mine    <target>         fix candidates -> verbatim injections
  etna.py gate    <target>         build + normal suite per injection (strict check)
  etna.py measure <target>         etna-mode suite per strict injection
  etna.py all     <target> <tag>

State lives in ~/pbt/state/<target>/. Upstream tests and properties are never
edited; only the proptest/quickcheck runner is swapped (via [patch.crates-io])
for the etna-mode copy, which behaves like upstream unless ETNA_PBT_LOG is set.
"""
import hashlib, json, os, re, shutil, signal, subprocess, sys, time
from pathlib import Path

HOME = Path.home() / "pbt"
SRC, WORK, STATE, RUNNERS = HOME / "src", HOME / "work", HOME / "state", HOME / "runners"
JOBS = os.environ.get("ETNA_JOBS", "4")
SUITE_TIMEOUT = int(os.environ.get("ETNA_SUITE_TIMEOUT", "2400"))
ETNA_CASES = os.environ.get("ETNA_CASES", "100000")
ETNA_TIME_MS = os.environ.get("ETNA_TIME_MS", "10000")

FIXISH = re.compile(r"(^fix(\([^)]*\))?(!)?:|^bugfix\b|\bfix(e[sd]|ing)?\b|\bregression\b|\bCVE-\d|\bpanic|\boverflow|\bunderflow|\bincorrect|\bwrong\b|\bbug\b|\bcrash|\bUB\b|\bunsound)", re.I)
SKIP = re.compile(r"(^chore|^bump|version bump|^release\b|^docs?\b|^ci\b|^style|typo|changelog|readme|clippy|\bwarnings?\b|\bdocs?\b|\bci\b|\bbenchmark|\bfmt\b|rustfmt|\bmsrv\b|\bbuild\b|\bcompile|\bdeprecat)", re.I)
TEST_FILE = re.compile(r"(^|/)(tests?|benches|examples|fuzz|test-utils?|testing)/|(^|/)tests?\.rs$|_tests?\.rs$|(^|/)test_[^/]*\.rs$|proptest|quickcheck")


def sh(cmd, cwd=None, timeout=None, env=None, log=None, check=False):
    """Run in its own process group; kill the whole group on timeout."""
    out = open(log, "w") if log else subprocess.PIPE
    p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=out, stderr=subprocess.STDOUT,
                         text=True, shell=isinstance(cmd, str), start_new_session=True)
    try:
        so, _ = p.communicate(timeout=timeout)
        rc = p.returncode
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        p.communicate()
        so, rc = None, "timeout"
    if log:
        out.close()
        so = Path(log).read_text(errors="ignore")
    if check and rc != 0:
        raise RuntimeError(f"{cmd} -> {rc}\n{(so or '')[-3000:]}")
    return rc, so or ""


def git(repo, *a, check=True):
    r = subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True)
    if check and r.returncode:
        raise RuntimeError(f"git {a}: {r.stderr[-2000:]}")
    return r.stdout


def jdump(p, v):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(v, indent=1))


def jload(p, d=None):
    return json.loads(Path(p).read_text()) if Path(p).exists() else d


class T:
    def __init__(self, name):
        self.name = name
        self.src = SRC / name
        self.tree = WORK / name / "tree"
        self.target_dir = WORK / name / "target"
        self.st = STATE / name
        self.meta = jload(self.st / "meta.json", {})

    @property
    def pkg(self):
        return self.tree / self.meta.get("subdir", "")

    def save(self):
        jdump(self.st / "meta.json", self.meta)

    def env(self, etna_log=None, seed=0):
        e = dict(os.environ, CARGO_TARGET_DIR=str(self.target_dir), CARGO_BUILD_JOBS=JOBS,
                 RUST_TEST_THREADS=JOBS, CARGO_TERM_COLOR="never", RUST_BACKTRACE="0",
                 CARGO_INCREMENTAL="1")
        for k in ("ETNA_PBT_LOG", "PROPTEST_CASES", "QUICKCHECK_TESTS"):
            e.pop(k, None)
        if self.meta.get("cap_lints"):
            e["RUSTFLAGS"] = "--cap-lints=warn"  # the release's own deny/forbid lints vs a newer rustc
        if etna_log:
            # optimised build with debug assertions and overflow checks kept on:
            # only makes sampling faster; the per-case outcome is what we measure
            e.update(ETNA_PBT_LOG=str(etna_log), ETNA_PBT_CASES=ETNA_CASES,
                     ETNA_PBT_TIME_MS=ETNA_TIME_MS, ETNA_PBT_SEED=str(seed),
                     CARGO_TARGET_DIR=str(self.target_dir) + "-etna")
            for prof in ("DEV", "TEST"):
                e.update({f"CARGO_PROFILE_{prof}_OPT_LEVEL": "2",
                          f"CARGO_PROFILE_{prof}_DEBUG_ASSERTIONS": "true",
                          f"CARGO_PROFILE_{prof}_OVERFLOW_CHECKS": "true",
                          f"CARGO_PROFILE_{prof}_DEBUG": "0"})
        return e

    def cargo(self, sub, extra=""):
        return f"cargo {sub} --tests --offline --config {self.st/'patch.toml'} {self.meta['features']} {extra}"

    def reset(self):
        git(self.tree, "checkout", "-q", "--force", self.meta["tag"])
        git(self.tree, "clean", "-qfdx", "-e", "Cargo.lock")  # -x: tests can leave huge ignored files (nomt's test DBs)
        shutil.copy(self.st / "Cargo.lock", self.pkg / "Cargo.lock")


# ---------------------------------------------------------------- setup
def setup(name, tag, subdir="", main_pkg=None, features=None):
    subdir = "" if subdir in ("-", ".") else subdir
    t = T(name)
    t.st.mkdir(parents=True, exist_ok=True)
    t.meta.update(name=name, tag=tag, subdir=subdir, main_pkg=main_pkg or name, sha=git(t.src, "rev-parse", tag + "^{commit}").strip())
    if not t.tree.exists():
        t.tree.parent.mkdir(parents=True, exist_ok=True)
        git(t.src, "worktree", "add", "-q", "--detach", str(t.tree), tag)
    git(t.tree, "checkout", "-q", "--force", tag)
    git(t.tree, "clean", "-qfd")
    lockrel = str(Path(subdir) / "Cargo.lock") if subdir else "Cargo.lock"
    if not (t.pkg / "Cargo.lock").exists() or lockrel not in git(t.tree, "ls-files").split():
        sh("cargo generate-lockfile", cwd=t.pkg, check=True)
        t.meta["lock"] = "generated"
    else:
        t.meta["lock"] = "upstream"
    shutil.copy(t.pkg / "Cargo.lock", t.st / "Cargo.lock")
    # etna runners for every proptest / quickcheck 1.x in the lock
    lock = (t.st / "Cargo.lock").read_text()
    vers = re.findall(r'name = "(proptest|quickcheck)"\nversion = "([^"]+)"', lock)
    patch = ["[patch.crates-io]"]
    runners = {}
    for crate, v in sorted(set(vers)):
        if not v.startswith("1."):
            runners.setdefault("unsupported", []).append(f"{crate}-{v}")
            continue
        if crate in runners:
            runners.setdefault("unsupported", []).append(f"{crate}-{v} (second 1.x)")
            continue
        orig = RUNNERS / "orig" / f"{crate}-{v}"
        if not orig.exists():
            orig.parent.mkdir(parents=True, exist_ok=True)
            sh(f"curl -sL https://static.crates.io/crates/{crate}/{crate}-{v}.crate | tar xz -C {orig.parent}", check=True)
        out = RUNNERS / f"{crate}-{v}"
        if not out.exists():
            sh(["python3", str(Path(__file__).parent / "runner_patch.py"), str(orig), str(out)], check=True)
        runners[crate] = v
        patch.append(f'{crate} = {{ path = "{out}" }}')
    (t.st / "patch.toml").write_text("\n".join(patch) + "\n")
    t.meta["runners"] = runners
    sh("cargo fetch", cwd=t.pkg, env=t.env())
    # features: all-features if it builds, else default; whole workspace, else the main package
    mp = t.meta["main_pkg"]
    opts = [features] if features else ["--workspace --all-features", "--workspace", f"-p {mp} --all-features", f"-p {mp}"]
    opts = [(o, False) for o in opts] + [(o, True) for o in opts]
    for i, (feats, cap) in enumerate(opts):
        t.meta["cap_lints"] = cap
        t.meta["features"] = feats
        rc, out = sh(t.cargo("test", "--no-run"), cwd=t.pkg, env=t.env(), timeout=3600,
                     log=t.st / f"build-base-{i}.log")
        if rc == 0:
            break
    else:
        t.meta["setup_error"] = "base build failed"
        t.save()
        raise SystemExit(f"{name}: base build failed")
    warn = re.findall(r"warning: Patch `([^`]+)` was not used", out)
    t.meta["unused_patch"] = warn
    # baseline normal suite
    t0 = time.time()
    rc, out = sh(t.cargo("test", "--no-fail-fast"), cwd=t.pkg, env=t.env(), timeout=SUITE_TIMEOUT,
                 log=t.st / "base-normal.log")
    t.meta["base_suite_s"] = round(time.time() - t0)
    res = parse_results(out)
    jdump(t.st / "base-results.json", res)
    t.meta["base_tests"] = len(res)
    t.meta["base_failing"] = sorted(k for k, v in res.items() if v != "ok")
    t.save()
    base_etna(t)


def skip_args(t):
    """properties excluded from etna runs (e.g. ones that hang on some inputs)"""
    sk = t.meta.get("etna_skip", [])
    return (" -- " + " ".join(f"--skip '{s}'" for s in sk)) if sk else ""


def base_etna(t):
    for seed in (0, 1):
        log = t.st / f"base-etna-{seed}.jsonl"
        log.unlink(missing_ok=True)
        t0 = time.time()
        sh(t.cargo("test", "--no-fail-fast") + skip_args(t), cwd=t.pkg, env=t.env(log, seed), timeout=SUITE_TIMEOUT * 3,
           log=t.st / f"base-etna-{seed}.log")
        t.meta[f"base_etna_s_{seed}"] = round(time.time() - t0)
    props = [json.loads(l) for l in open(t.st / "base-etna-0.jsonl")] if (t.st / "base-etna-0.jsonl").exists() else []
    t.meta["properties"] = len({(p["test"], p["src"], p["call"]) for p in props})
    t.save()
    m = t.meta
    print(json.dumps({k: m.get(k) for k in ("name", "tag", "features", "runners", "base_tests", "base_suite_s", "properties", "base_etna_s_0")}))


RUNNING = re.compile(r"^\s*Running (?:unittests )?(\S+)(?: \((\S+)\))?", re.M)
RESULT = re.compile(r"^test (\S+) \.\.\. (ok|FAILED|ignored|bench)", re.M)


def parse_results(out):
    """{binary::test: status}; binary = the cargo 'Running' source path."""
    res, cur = {}, "?"
    for line in out.splitlines():
        m = RUNNING.match(line)
        if m:
            cur = m.group(1)
            continue
        m = RESULT.match(line)
        if m:
            res[f"{cur}::{m.group(1)}"] = m.group(2)
    if "Doc-tests" in out:
        pass
    return res


# ---------------------------------------------------------------- mining
def test_regions(text):
    """Line ranges (1-based, inclusive) that are test code inside a source file."""
    lines = text.split("\n")
    regions = []
    i = 0
    starts = re.compile(r"^\s*#\[(cfg\(test\)|test\b|quickcheck|proptest|cfg\(all\(test|cfg\(any\(test|tokio::test)|^\s*(proptest!|quickcheck!)\s*[\{\(]")
    while i < len(lines):
        if starts.search(lines[i]):
            j, depth, seen = i, 0, False
            while j < len(lines):
                code = re.sub(r"//.*|\"(\\.|[^\"\\])*\"|'(\\.|[^'\\])'", "", lines[j])
                depth += code.count("{") - code.count("}")
                if "{" in code:
                    seen = True
                if seen and depth <= 0:
                    break
                if not seen and code.rstrip().endswith(";") and j > i:
                    break  # e.g. #[cfg(test)] use foo;
                j += 1
            regions.append((i + 1, j + 1))
            i = j + 1
        else:
            i += 1
    return regions


def in_regions(n, regions):
    return any(a <= n <= b for a, b in regions)


HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def split_diff(repo, sha):
    """Returns (impl_patch_text, test_names_added, test_files, impl_files)."""
    parent = sha + "^"
    files = [f for f in git(repo, "diff", "--name-only", parent, sha).split() if f.endswith(".rs")]
    impl_chunks, tests, test_files, impl_files = [], set(), [], []
    for f in files:
        diff = git(repo, "diff", "-U3", "--no-color", parent, sha, "--", f)
        if not diff.strip():
            continue
        if TEST_FILE.search(f):
            test_files.append(f)
            for m in re.finditer(r"^\+.*\bfn\s+(\w+)", diff, re.M):
                tests.add(m.group(1))
            continue
        new = git(repo, "show", f"{sha}:{f}", check=False)
        old = git(repo, "show", f"{parent}:{f}", check=False)
        rn, ro = test_regions(new), test_regions(old)
        header, hunks, cur = [], [], None
        for line in diff.split("\n"):
            if line.startswith("@@"):
                cur = [line]
                hunks.append(cur)
            elif cur is None:
                header.append(line)
            else:
                cur.append(line)
        keep = []
        for h in hunks:
            m = HUNK.match(h[0])
            o, nn = int(m.group(1)), int(m.group(3))
            is_test, changed = True, False
            for l in h[1:]:
                if l.startswith("+"):
                    changed = True
                    if not in_regions(nn, rn):
                        is_test = False
                    nn += 1
                elif l.startswith("-"):
                    changed = True
                    if not in_regions(o, ro):
                        is_test = False
                    o += 1
                elif l.startswith(" "):
                    o += 1
                    nn += 1
            if not changed:
                continue
            if is_test:
                for l in h[1:]:
                    mm = re.match(r"^\+.*\bfn\s+(\w+)", l)
                    if mm:
                        tests.add(mm.group(1))
            else:
                keep.append(h)
        if keep:
            impl_files.append(f)
            impl_chunks.append("\n".join(header) + "\n" + "\n".join("\n".join(h) for h in keep) + "\n")
    return "".join(impl_chunks), sorted(tests), test_files, impl_files


def mine(name, broad=False):
    """Fix-like subjects (with or without a test change), plus, with broad, any
    other non-chore commit that changes both implementation and tests."""
    t = T(name)
    shas = git(t.src, "log", "--no-merges", "--format=%H\t%s", t.meta["sha"]).splitlines()
    cands = []
    for line in shas:
        sha, subj = line.split("\t", 1)
        if SKIP.search(subj):
            continue
        fixish = bool(FIXISH.search(subj))
        if not fixish and not broad:
            continue
        cands.append((sha, subj, fixish))
    old = {}
    if (t.st / "candidates.jsonl").exists():
        old = {r["id"]: r for r in map(json.loads, open(t.st / "candidates.jsonl"))}
    t.meta["candidates"] = len(cands)
    out = []
    seen_inj = {}
    t.reset()
    for sha, subj, fixish in cands:
        bid = sha[:12]
        bd = t.st / "bugs" / bid
        if bid in old and old[bid].get("status") != "no_test_lead":
            out.append(old[bid])
            if old[bid].get("status") == "injected":
                seen_inj[hashlib.sha1((bd / "injection.patch").read_bytes()).hexdigest()] = bid
            continue
        rec = dict(id=bid, sha=sha, subject=subj, fixish=fixish,
                   date=git(t.src, "log", "-1", "--format=%cs", sha).strip())
        try:
            impl, tests, tfiles, ifiles = split_diff(t.src, sha)
        except Exception as e:
            rec.update(status="split_error", why=str(e)[:300])
            out.append(rec)
            continue
        rec.update(oracle_names=tests, test_files=tfiles, impl_files=ifiles)
        if not impl.strip():
            rec.update(status="no_impl_change")
        elif not tests and not fixish:
            rec.update(status="no_test_lead")
        else:
            rec["test_lead"] = bool(tests)
            bd.mkdir(parents=True, exist_ok=True)
            (bd / "fix-impl.patch").write_text(impl)
            how = None
            for args in (["-R"], ["-R", "-C1"], ["-R", "--3way"]):
                r = subprocess.run(["git", "-C", str(t.tree), "apply", *args, str(bd / "fix-impl.patch")],
                                   capture_output=True, text=True)
                if r.returncode == 0:
                    how = " ".join(args)
                    break
                t.reset()
            if how:
                inj = git(t.tree, "diff", "--no-color", t.meta["tag"], "--", ".", ":(exclude)Cargo.lock")
                if "<<<<<<<" in inj or not inj.strip():
                    rec.update(status="apply_conflict" if inj.strip() else "already_reverted")
                else:
                    h = hashlib.sha1(inj.encode()).hexdigest()
                    if h in seen_inj:
                        rec.update(status="duplicate", of=seen_inj[h])
                    else:
                        seen_inj[h] = bid
                        (bd / "injection.patch").write_text(inj)
                        rec.update(status="injected", apply=how, injection_lines=sum(1 for l in inj.split("\n") if l[:1] in "+-" and l[:3] not in ("+++", "---")))
            else:
                rec.update(status="no_apply")
            t.reset()
        out.append(rec)
    with open(t.st / "candidates.jsonl", "w") as f:
        for r in out:
            f.write(json.dumps(r) + "\n")
    t.save()
    from collections import Counter
    print(name, len(cands), dict(Counter(r["status"] for r in out)))


# ---------------------------------------------------------------- gate
def load_cands(t):
    return [json.loads(l) for l in open(t.st / "candidates.jsonl")]


def gate(name, ids=None):
    t = T(name)
    base = jload(t.st / "base-results.json")
    base_ok = {k for k, v in base.items() if v == "ok"}
    cap = int(os.environ.get("ETNA_GATE_MAX", "0"))
    recs = sorted(load_cands(t), key=lambda r: (not r.get("fixish", True), not r.get("oracle_names")))
    gated = sum(1 for r in recs if (t.st / "bugs" / r["id"] / "gate.json").exists())
    t_end = time.time() + float(os.environ.get("ETNA_GATE_HOURS", "0") or 0) * 3600
    for rec in recs:
        if os.environ.get("ETNA_GATE_HOURS") and time.time() > t_end:
            print(name, "gate time cap reached", flush=True)
            break
        if cap and gated >= cap and not (t.st / "bugs" / rec["id"] / "adapt.json").exists():
            continue
        bd = t.st / "bugs" / rec["id"]
        adapted = (bd / "adapt.json").exists() and json.loads((bd / "adapt.json").read_text()).get("status") == "adapted"
        if (rec["status"] != "injected" and not adapted) or (ids and rec["id"] not in ids):
            continue
        if (bd / "gate.json").exists():
            continue
        t.reset()
        if subprocess.run(["git", "-C", str(t.tree), "apply", str(bd / "injection.patch")]).returncode:
            jdump(bd / "gate.json", dict(id=rec["id"], gate="apply_fail"))
            continue
        rc, out = sh(t.cargo("test", "--no-run"), cwd=t.pkg, env=t.env(), timeout=3600, log=bd / "build.log")
        g = dict(id=rec["id"])
        if rc != 0:
            g.update(gate="build_fail")
        else:
            t0 = time.time()
            to = min(SUITE_TIMEOUT, max(600, 5 * (t.meta.get("base_suite_s") or SUITE_TIMEOUT)))
            rc, out = sh(t.cargo("test", "--no-fail-fast"), cwd=t.pkg, env=t.env(), timeout=to,
                         log=bd / "normal.log")
            g["suite_s"] = round(time.time() - t0)
            res = parse_results(out)
            failed = sorted(k for k in base_ok if res.get(k) != "ok")
            names = set(rec["oracle_names"])
            oracle_hit = [k for k in failed if k.rsplit("::", 1)[-1] in names]
            g["tier"] = "adapted" if adapted else "verbatim"
            g.update(gate="timeout" if rc == "timeout" else "ran", failed=failed[:200], n_failed=len(failed),
                     missing=sum(1 for k in base_ok if k not in res), oracle_failed=oracle_hit,
                     strict=bool(oracle_hit))
        jdump(bd / "gate.json", g)
        gated += 1
        print(name, rec["id"], g.get("gate"), "strict" if g.get("strict") else "", g.get("n_failed", ""), flush=True)
    t.reset()


# ---------------------------------------------------------------- measure
def measure(name, seeds=(0,), only_strict=False):
    t = T(name)
    if t.meta.get("properties") == 0:
        print(name, "no property tests ran (unsupported framework version?); skipping measure")
        return
    t_end = time.time() + float(os.environ.get("ETNA_MEASURE_HOURS", "0") or 0) * 3600
    for rec in load_cands(t):
        if os.environ.get("ETNA_MEASURE_HOURS") and time.time() > t_end:
            print(name, "measure time cap reached", flush=True)
            break
        bd = t.st / "bugs" / rec["id"]
        g = jload(bd / "gate.json")
        if not g or g.get("gate") not in ("ran", "timeout"):
            continue
        if only_strict and not g.get("strict"):
            continue
        lp = HOME / "triage" / f"{name}__{rec['id']}.json"
        if lp.exists() and json.loads(lp.read_text()).get("kind") != "bug" and not g.get("strict"):
            continue  # labelled not-a-bug: not worth an etna run
        for seed in seeds:
            log = bd / f"etna-{seed}.jsonl"
            if (bd / f"etna-{seed}.done").exists():
                continue
            t.reset()
            subprocess.run(["git", "-C", str(t.tree), "apply", str(bd / "injection.patch")], check=True)
            log.unlink(missing_ok=True)
            t0 = time.time()
            rc, _ = sh(t.cargo("test", "--no-fail-fast") + skip_args(t), cwd=t.pkg, env=t.env(log, seed),
                       timeout=SUITE_TIMEOUT * 3, log=bd / f"etna-{seed}.log")
            (bd / f"etna-{seed}.done").write_text(json.dumps(dict(rc=rc, s=round(time.time() - t0))))
            print(name, rec["id"], "etna", seed, rc, round(time.time() - t0), flush=True)
    t.reset()


def main():
    cmd, name = sys.argv[1], sys.argv[2]
    if cmd == "setup":
        setup(name, sys.argv[3], *(sys.argv[4:7]))
    elif cmd == "base-etna":
        t = T(name)
        t.reset()
        base_etna(t)
    elif cmd == "mine":
        mine(name, broad="--broad" in sys.argv)
    elif cmd == "gate":
        gate(name, sys.argv[3:] or None)
    elif cmd == "measure":
        measure(name)
    elif cmd == "all":
        if not (STATE / name / "base-results.json").exists():
            setup(name, sys.argv[3], *(sys.argv[4:7]))
        if not (STATE / name / "candidates.jsonl").exists():
            mine(name)
        gate(name)
        measure(name)


if __name__ == "__main__":
    main()
