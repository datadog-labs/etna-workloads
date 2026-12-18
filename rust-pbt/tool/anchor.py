#!/usr/bin/env python3
"""Reference anchor for adapted strict bugs.

At the original fix commit, reverse the fix's implementation hunks (the
parent's code with the fix's tests) and run the oracle tests. The anchor holds
when an oracle test passes at the fix commit and fails with the reversal.
signature = "exact" when the adapted injection on the release fails one of the
same oracle tests, "differs" otherwise.

  anchor.py run <target>     -> state/<target>/bugs/<id>/anchor.json
"""
import json, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import etna as E  # noqa

TIMEOUT = 2400


def package_roots(wt, files):
    roots = []
    for f in files:
        p = (wt / f).parent
        while p != wt and not (p / "Cargo.toml").exists():
            p = p.parent
        if (p / "Cargo.toml").exists() and p not in roots:
            roots.append(p)
    return roots


def per_target(pkg, env, names, log):
    r = subprocess.run(["cargo", "metadata", "--no-deps", "--format-version", "1", "--offline"], cwd=pkg, env=env,
                       capture_output=True, text=True)
    if r.returncode:
        return None
    md = json.loads(r.stdout)
    members = set(md.get("workspace_members", []))
    parts, any_ok = [], False
    flt = " ".join(f"'{n}'" for n in sorted(names))
    for p in md["packages"]:
        if p["id"] not in members:
            continue
        for tg in p["targets"]:
            kinds = set(tg["kind"])
            if "lib" in kinds or "proc-macro" in kinds:
                sel = "--lib"
            elif "test" in kinds:
                sel = f"--test '{tg['name']}'"
            else:
                continue
            rc, out = E.sh(f"cargo test -p {p['name']} {sel} --all-features -- {flt}", cwd=pkg, env=env, timeout=TIMEOUT)
            if "error: could not compile" in out or "error[E" in out:
                rc, out = E.sh(f"cargo test -p {p['name']} {sel} -- {flt}", cwd=pkg, env=env, timeout=TIMEOUT)
            if "error: could not compile" in out or "error[E" in out:
                continue
            any_ok = True
            parts.append(out)
    Path(log).write_text("\n".join(parts)[-2_000_000:])
    return "\n".join(parts) if any_ok else None


def run(name):
    t = E.T(name)
    wt = E.WORK / name / "anchor"
    if not wt.exists():
        E.git(t.src, "worktree", "add", "-q", "--detach", str(wt), t.meta["sha"])
    env = t.env()
    env["CARGO_TARGET_DIR"] = str(E.WORK / name / "target-anchor")
    env["RUSTFLAGS"] = "--cap-lints=warn"  # old code vs new lints; lints only
    for line in open(t.st / "candidates.jsonl"):
        rec = json.loads(line)
        bd = t.st / "bugs" / rec["id"]
        g = E.jload(bd / "gate.json")
        if not g or g.get("tier") != "adapted" or not g.get("strict") or (bd / "anchor.json").exists():
            continue
        res = dict(id=rec["id"], fix=rec["sha"])
        names = set(rec["oracle_names"])
        E.git(wt, "checkout", "-q", "--force", rec["sha"])
        E.git(wt, "clean", "-qfdx", "-e", "target*")
        pkg = wt / t.meta.get("subdir", "")
        if not (pkg / "Cargo.toml").exists():
            pkg = wt
        if not (pkg / "Cargo.lock").exists():
            E.sh("cargo generate-lockfile", cwd=pkg, env=env, timeout=600)
        roots = package_roots(wt, rec.get("test_files", []) + rec.get("impl_files", [])) or [pkg]
        outs = {}
        for side in ("fixed", "reversed"):
            if side == "reversed":
                r = subprocess.run(["git", "-C", str(wt), "apply", "-R", str(bd / "fix-impl.patch")],
                                   capture_output=True, text=True)
                if r.returncode:
                    res.update(anchor="reverse_fails", why=r.stderr[-500:])
                    break
            parts, built = [], False
            for root in roots:
                if not (root / "Cargo.lock").exists() and not any((p / "Cargo.lock").exists() for p in root.parents if wt in p.parents or p == wt):
                    E.sh("cargo generate-lockfile", cwd=root, env=env, timeout=600)
                for f in ("--all-features", ""):
                    rc, out = E.sh(f"cargo test --tests {f} --no-fail-fast -- " + " ".join(f"'{n}'" for n in sorted(names)),
                                   cwd=root, env=env, timeout=TIMEOUT)
                    if "error: could not compile" not in out and "error[E" not in out and "failed to select" not in out:
                        built = True
                        parts.append(out)
                        break
                else:
                    o = per_target(root, env, names, bd / f"anchor-{side}-targets.log")
                    if o is not None:
                        built = True
                        parts.append(o)
                        res[f"{side}_per_target"] = True
            out = "\n".join(parts)
            (bd / f"anchor-{side}.log").write_text(out[-3_000_000:])
            if not built:
                res.update(anchor=f"build_fails_{side}")
                break
            outs[side] = E.parse_results(out)
        else:
            fx, rv = outs["fixed"], outs["reversed"]
            pick = lambda d, st: {k.rsplit("::", 1)[-1] for k, v in d.items() if v == st and k.rsplit("::", 1)[-1] in names}
            ok_fixed = pick(fx, "ok")
            fail_rev = pick(rv, "FAILED") & ok_fixed
            adapted_fail = {k.rsplit("::", 1)[-1] for k in g.get("oracle_failed", [])}
            res.update(anchor="holds" if fail_rev else "no_oracle_failure",
                       oracle_ok_fixed=sorted(ok_fixed), oracle_failed_reversed=sorted(fail_rev),
                       signature=("exact" if fail_rev & adapted_fail else "differs") if fail_rev else None)
        E.jdump(bd / "anchor.json", res)
        print(name, rec["id"], res.get("anchor"), res.get("signature") or "", flush=True)
    E.git(wt, "checkout", "-q", "--force", t.meta["sha"])


if __name__ == "__main__":
    run(sys.argv[2])
