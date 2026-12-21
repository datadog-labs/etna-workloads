#!/usr/bin/env python3
"""Build the rust-pbt/ workload directory for datadog-labs/etna-workloads.

  export.py <out_dir>     (default ~/pbt/export/rust-pbt)

Per crate with confirmed strict bugs: rust-pbt/<crate>/ with README, LICENSE,
NOTICE, LICENSE-3rdparty.csv, marauder.toml, Cargo.lock, index.jsonl,
bin/{setup,apply,check-test,check-pbt}.sh, patches/<crate>_<id>.patch and
bugs/<id>/{injection.patch, meta.json, oracle.json, pbt.json, RATIONALE.md}.
"""
import collections, json, math, os, re, shutil, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import etna as E  # noqa
import analyze_etna as A  # noqa
import confirm as C  # noqa

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else E.HOME / "export" / "rust-pbt"
TARGETS = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent / "targets.tsv"
TOOL_FILES = ["etna.py", "runner_patch.py", "coverage.py", "triage.py", "adapt_rs.py", "anchor.py", "confirm.py",
              "analyze_etna.py", "export.py", "targets.tsv", "runner-config.sh"]

INFO = {  # crate dir, upstream url, licence (SPDX), licence files at the tag
    "compact_str": ("compact_str", "https://github.com/ParkMyCar/compact_str", "MIT"),
    "time": ("time", "https://github.com/time-rs/time", "MIT OR Apache-2.0"),
    "rangemap": ("rangemap", "https://github.com/jeffparsons/rangemap", "MIT OR Apache-2.0"),
    "roaring": ("roaring", "https://github.com/RoaringBitmap/roaring-rs", "MIT OR Apache-2.0"),
    "etherparse": ("etherparse", "https://github.com/JulianSchmid/etherparse", "MIT OR Apache-2.0"),
    "stable-structures": ("ic-stable-structures", "https://github.com/dfinity/stable-structures", "Apache-2.0"),
    "vt100": ("vt100", "https://github.com/doy/vt100-rust", "MIT"),
    "bnum": ("bnum", "https://github.com/isaacholt100/bnum", "MIT OR Apache-2.0"),
    "zlib-rs": ("zlib-rs", "https://github.com/trifectatechfoundation/zlib-rs", "Zlib"),
    "nalgebra": ("nalgebra", "https://github.com/dimforge/nalgebra", "Apache-2.0"),
    "tantivy": ("tantivy", "https://github.com/quickwit-oss/tantivy", "MIT"),
    "rust-crdt": ("crdts", "https://github.com/rust-crdt/rust-crdt", "Apache-2.0"),
    "num-bigint": ("num-bigint", "https://github.com/rust-num/num-bigint", "MIT OR Apache-2.0"),
}

DIRMAP = {"formats": "rustcrypto-formats", "elliptic-curves": "rustcrypto-elliptic-curves", "flate2-rs": "flate2",
          "rust-libp2p": "libp2p", "criterion.rs": "criterion", "lexpr-rs": "lexpr", "rust_radix_trie": "radix_trie",
          "atoi-rs": "atoi", "liblzma-rs": "liblzma", "parity-common": "parity-common", "rust-multiaddr": "multiaddr", "utils": "rustcrypto-utils", "core": "alloy-core"}
_i2 = Path(__file__).parent / "info2.json"
if _i2.exists():
    for _n, (_u, _l) in json.loads(_i2.read_text()).items():
        INFO.setdefault(_n, (DIRMAP.get(_n, _n), _u, _l))

DD_NOTICE = """Datadog etna-workloads: rust-pbt/{d}
Copyright 2026-Present Datadog, Inc.

This product includes software developed at Datadog, Inc. (https://www.datadoghq.com/).

This directory contains material derived from {name} ({url}),
licensed under {lic}; see LICENSE in this directory.
"""


def git(t, *a):
    return subprocess.run(["git", "-C", str(t.src), *a], capture_output=True, text=True).stdout


def patch_files(p):
    return sorted(set(re.findall(r"^\+\+\+ b/(\S+)", p, re.M)))


def to_plain(p):
    """git diff -> plain unified diff (---/+++ and hunks only), as the other workloads ship."""
    out = []
    for l in p.split("\n"):
        if l.startswith(("diff --git", "index ", "new file mode", "deleted file mode", "old mode", "new mode", "similarity", "rename ")):
            continue
        out.append(l)
    return "\n".join(out)


def pbt_summary(t, bid, clean):
    bd = t.st / "bugs" / bid
    runs = A.load(bd / "etna-0.jsonl")
    if not runs:
        return None
    props = []
    for r in runs:
        cn, cf = clean.get(A.key(r), (0, 0))
        if r["fails"] == 0 or r["n"] == 0 or not A.significant(r["fails"], r["n"], cn, cf):
            continue
        p = r["fails"] / r["n"]
        props.append(dict(property=r["test"], framework=r["fw"], configured_cases=r["configured"], cases_run=r["n"],
                          failing_cases=r["fails"], first_failing_indices=r["first_fails"][:5], p_case=p,
                          p_detect_configured=round(A.pdetect(p, r["configured"]), 4),
                          clean_cases=cn, clean_failures=cf))
    miss = lambda f: math.prod(1 - f(pp) for pp in props) if props else 1.0
    return dict(properties_run=len({A.key(r) for r in runs}), properties_catching=props,
                p_detect_configured=round(1 - miss(lambda pp: pp["p_detect_configured"]), 4),
                p_detect_at={str(b): round(1 - miss(lambda pp, b=b: A.pdetect(pp["p_case"], b)), 4) for b in A.BUDGETS},
                method="etna-mode runner, seed 0: up to 100000 cases or 10 s per property, no stop at first failure; "
                       "a property counts when its failure rate is above its rate on the clean release (two seeds, "
                       "one-sided Poisson test, alpha 1e-3); p_detect = 1-(1-p)^n per property, combined over properties")


def export_target(name, out):
    t = E.T(name)
    if not (t.st / "candidates.jsonl").exists():
        return None
    d, url, lic = INFO[name]
    lic = re.sub(r"\b(or|and|with)\b", lambda m: m.group(1).upper(), lic)
    rows = []
    clean = collections.defaultdict(lambda: [0, 0])
    for s in (0, 1):
        for r in A.load(t.st / f"base-etna-{s}.jsonl"):
            clean[A.key(r)][0] += r["n"]
            clean[A.key(r)][1] += r["fails"]
    for rec, g, lab in C.candidates(t):
        bd = t.st / "bugs" / rec["id"]
        cf = E.jload(bd / "confirm.json")
        if not cf or not cf.get("confirmed"):
            continue
        inj = (bd / "injection.patch").read_text()
        tier = g.get("tier", "verbatim")
        inj_files = patch_files(inj)
        fix_files = rec.get("impl_files", [])
        loc = "subset" if set(inj_files) <= set(fix_files) else ("disjoint" if not set(inj_files) & set(fix_files) else "overlap")
        tags = git(t, "tag", "--contains", rec["sha"], "--sort=creatordate").split()
        meta = dict(id=rec["id"], fix_commit=rec["sha"], fix_date=rec["date"], fix_subject=rec["subject"],
                    reports=re.findall(r"#(\d+)", rec["subject"]), fixed_in_release=tags[0] if tags else None,
                    provenance=tier, tier="strict", kind=lab.get("kind"), symptom=lab.get("symptom"),
                    summary=lab.get("summary"), injected_files=inj_files, fix_impl_files=fix_files, locality=loc,
                    oracle_tests=cf["oracle"], fix_subject_fix_like=rec.get("fixish", True))
        if tier == "verbatim":
            meta["apply_mode"] = {"-R": "exact", "-R -C1": "reduced_context", "-R --3way": "3way"}.get(rec.get("apply"), rec.get("apply"))
        else:
            a = E.jload(bd / "anchor.json", {})
            meta.update(model="claude-sonnet (Claude Code)", anchor="ok", signature_equivalence=a.get("signature"),
                        anchor_oracle_failed=a.get("oracle_failed_reversed"))
        pbt = pbt_summary(t, rec["id"], clean)
        if pbt:
            meta["pbt_catches"] = bool(pbt["properties_catching"])
        rows.append((rec["id"], meta, inj, pbt, cf, bd))
    if not rows:
        return None
    w = out / d
    if w.exists():
        shutil.rmtree(w)
    (w / "bugs").mkdir(parents=True)
    (w / "patches").mkdir()
    (w / "bin").mkdir()
    for bid, meta, inj, pbt, cf, bd in sorted(rows):
        b = w / "bugs" / bid
        b.mkdir()
        plain = to_plain(inj)
        (b / "injection.patch").write_text(plain)
        (w / "patches" / f"{d.replace('-', '_')}_{bid}.patch").write_text(plain)
        (b / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
        (b / "oracle.json").write_text(json.dumps(dict(tests=cf["oracle"], note=(
            "upstream Rust tests (cargo test target::path) added or changed by the fix, that pass on clean "
            f"{t.meta['tag']} in two runs and fail with the injection in two runs")), indent=2) + "\n")
        if pbt:
            (b / "pbt.json").write_text(json.dumps(pbt, indent=2) + "\n")
        if (bd / "RATIONALE.md").exists():
            shutil.copy(bd / "RATIONALE.md", b / "RATIONALE.md")
    with open(w / "index.jsonl", "w") as f:
        for bid, meta, *_ in sorted(rows):
            f.write(json.dumps(meta, sort_keys=True) + "\n")
    shutil.copy(t.st / "Cargo.lock", w / "Cargo.lock")
    sub = t.meta.get("subdir", "")
    (w / "marauder.toml").write_text('languages = []\nignore = ["target", "benches", "fuzz"]\nuse_gitignore = false\ncustom_languages = []\n')
    write_bin(w, t, d, url, sub)
    write_license(w, t, d, url, lic)
    n = len(rows)
    prov = collections.Counter(m["provenance"] for _, m, *_ in rows)
    caught = [m for _, m, *_ in rows if m.get("pbt_catches")]
    write_readme(w, t, d, url, lic, rows, prov, caught)
    return dict(dir=d, name=name, tag=t.meta["tag"], lic=lic, url=url, n=n, prov=dict(prov), pbt=len(caught))


def write_bin(w, t, d, url, sub):
    tag = t.meta["tag"]
    lock = f"{sub}/Cargo.lock" if sub else "Cargo.lock"
    feats = t.meta["features"]
    sha = t.meta["sha"]
    if tag == "etna-base":  # no usable release tag: a pinned commit of the default branch
        clone = (f'git clone --quiet {url}.git "$dest"\n'
                 f'git -C "$dest" checkout --quiet {sha}')
    else:
        clone = f'git clone --quiet --depth 1 --branch {tag} {url}.git "$dest"'
    (w / "bin" / "setup.sh").write_text(f"""#!/bin/bash
# Make a Marauders project out of {d} {tag} and this workload's bugs.
#   bin/setup.sh <dest>
# Then: marauders list|set|unset --path <dest> [--variant {d.replace('-', '_')}_<id>]
set -eu
here="$(cd "$(dirname "$0")/.." && pwd)"
dest="${{1:?usage: bin/setup.sh <dest>}}"
if [ -e "$dest" ]; then echo "$dest already exists" >&2; exit 1; fi
{clone}
cp "$here/Cargo.lock" "$dest/{lock}"   # the lockfile every result was produced with
cp -R "$here/patches" "$dest/patches"
cp "$here/marauder.toml" "$dest/marauder.toml"
echo "{d} {tag} with $(ls "$dest/patches" | wc -l | tr -d ' ') bug variants in $dest"
""")
    (w / "bin" / "apply.sh").write_text(f"""#!/bin/bash
# Apply a bug's injection to an unmodified {d} {tag} tree.
#   bin/apply.sh <bug-id> <tree> [-R]   (-R removes it again)
set -eu
here="$(cd "$(dirname "$0")/.." && pwd)"
patch -p1 --batch ${{3:-}} -d "$2" < "$here/bugs/$1/injection.patch"
""")
    (w / "bin" / "check-test.sh").write_text(f"""#!/bin/bash
# Run a bug's oracle tests (the upstream tests its fix added) in TREE.
# Exit 1 when an oracle test fails (bug observed), 0 when all pass.
#   bin/check-test.sh <bug-id> <tree>
set -u
here="$(cd "$(dirname "$0")/.." && pwd)"
tree="$(cd "$2" && pwd)"
names=$(python3 -c 'import json,sys; print(" ".join(t.rsplit("::",1)[-1] for t in json.load(open(sys.argv[1]))["tests"]))' "$here/bugs/$1/oracle.json")
out=$(cd "$tree/{sub}" && cargo test --tests {feats} --no-fail-fast -- $names 2>&1)
echo "$out" | grep -E '^test .* \\.\\.\\. (ok|FAILED)$'
echo "$out" | grep -qE '^test .* \\.\\.\\. FAILED$' && exit 1
exit 0
""")
    (w / "bin" / "check-pbt.sh").write_text(f"""#!/bin/bash
# Measure every property test in TREE with the etna-mode runner (see ../tool/README.md):
# per property, the configured case count and the failure rate over up to 100000 cases.
#   bin/check-pbt.sh <tree> <out.jsonl> [seed]
set -eu
here="$(cd "$(dirname "$0")/.." && pwd)"
tree="$(cd "$1" && pwd)"; out="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"
patch=$("$here/../tool/runner-config.sh" "$tree/{lock}")
cd "$tree/{sub}"
ETNA_PBT_LOG="$out" ETNA_PBT_CASES=100000 ETNA_PBT_TIME_MS=10000 ETNA_PBT_SEED=${{3:-0}} \\
  CARGO_PROFILE_DEV_OPT_LEVEL=2 CARGO_PROFILE_TEST_OPT_LEVEL=2 \\
  cargo test --tests --config "$patch" {feats} --no-fail-fast >/dev/null 2>&1 || true
echo "$(wc -l < "$out") property runs in $out"
""")
    for f in (w / "bin").iterdir():
        os.chmod(f, 0o755)


def license_files(t):
    names = git(t, "ls-tree", "--name-only", t.meta["tag"]).split()
    sub = t.meta.get("subdir")
    if sub:
        names += [f"{sub}/{n}" for n in git(t, "ls-tree", "--name-only", f"{t.meta['tag']}:{sub}").split()]
    found = [n for n in names if re.match(r"(.*/)?(LICEN[SC]E|COPYING)", n, re.I)]
    if found:
        return found
    # no top-level licence (e.g. RustCrypto monorepos): the licence files of the
    # sub-crates this workload's injections touch, one copy per distinct text
    alln = git(t, "ls-tree", "-r", "--name-only", t.meta["tag"]).split()
    lic = [n for n in alln if re.match(r"(.*/)?(LICEN[SC]E|COPYING)[^/]*$", n, re.I)]
    touched = set()
    for p in (t.st / "bugs").glob("*/injection.patch"):
        touched |= set(re.findall(r"^\+\+\+ b/(\S+)", p.read_text(), re.M))
    dirs = {str(Path(n).parent) for n in lic}
    keep, seen = [], set()
    for n in sorted(lic):
        dn = str(Path(n).parent)
        if any(f.startswith(dn + "/") for f in touched):
            txt = git(t, "show", f"{t.meta['tag']}:{n}")
            h = hash(re.sub(r"\s+", " ", txt))
            if h not in seen:
                seen.add(h)
                keep.append(n)
    return keep


def write_license(w, t, d, url, lic):
    tag = t.meta["tag"]
    files = license_files(t)
    body = [f"""Licensing of the rust-pbt/{d} workload
{'=' * (34 + len(d))}

Material derived from {d} ({url}): the injection patches (bugs/*/injection.patch,
patches/), the Cargo.lock it was built with, and the test names and commit
messages quoted in oracle.json, meta.json, pbt.json and RATIONALE.md. It is
derived from {d}'s source and test suite and is licensed under {lic}, below.

Everything else in this directory (the bin/ scripts, the README, and the
labels, measurements and verification records in meta.json, oracle.json,
pbt.json, index.jsonl and RATIONALE.md) is Copyright Datadog, Inc. and licensed
under the Apache License 2.0 (../../LICENSE).
"""]
    for f in files:
        txt = git(t, "show", f"{tag}:{f}")
        body.append(f"\nThe following is {d}'s {f} at {tag} ({url}/blob/{tag}/{f}), verbatim:\n\n" + "-" * 76 + "\n\n" + txt)
    (w / "LICENSE").write_text("\n".join(body))
    notice = DD_NOTICE.format(d=d, name=d, url=url, lic=lic)
    up = [n for n in git(t, "ls-tree", "--name-only", tag).split() if re.match(r"NOTICE", n, re.I)]
    for f in up:
        notice += f"\n{d}'s {f} at {tag} follows, verbatim:\n\n" + git(t, "show", f"{tag}:{f}")
    (w / "NOTICE").write_text(notice)
    holder = copyright_line(t, files)
    (w / "LICENSE-3rdparty.csv").write_text(f'Component,Origin,License,Copyright\n{d},{url},{lic},"{holder}"\n')


def copyright_line(t, files):
    for f in files:
        m = re.search(r"Copyright\s+(?:\(c\)\s*)?([^\n]*\d{4}[^\n]*)", git(t, "show", f"{t.meta['tag']}:{f}"))
        if m and "[yyyy]" not in m.group(0) and "{yyyy}" not in m.group(0):
            return m.group(0).strip().replace('"', "'")
    return f"Copyright the {t.name} contributors"


def write_readme(w, t, d, url, lic, rows, prov, caught):
    tag = t.meta["tag"] if t.meta["tag"] != "etna-base" else f"commit {t.meta['sha'][:12]}"
    n = len(rows)
    years = collections.Counter(m["fix_date"][:4] for _, m, *_ in rows)
    sym = collections.Counter(m["symptom"] for _, m, *_ in rows)
    cfg = sorted({pp["configured_cases"] for *_, pbt, cf, bd in rows if pbt for pp in pbt["properties_catching"]})
    lines = [f"# {d} {tag} workload", "",
             f"{n} historical bugs in [{d}]({url}), each re-injected into **{d} {tag}**",
             f"(git {t.meta['sha'][:12]}) as a patch, for evaluating testing tools, in particular",
             "property-based testing. Every bug comes from an upstream fix commit; the injection",
             "brings back the behaviour that commit fixed.", "",
             f"- Provenance: " + ", ".join(f"{v} {k}" for k, v in prov.most_common()),
             "  - verbatim: the upstream fix's implementation hunks, reversed on " + tag,
             "  - adapted: re-expressed on " + tag + " by a Claude agent (Sonnet) where the old hunks",
             "    no longer apply; RATIONALE.md maps each hunk to the fix. Anchored: at the original",
             "    fix commit, reversing the fix's implementation hunks fails the same oracle tests.",
             "- Fix years: " + ", ".join(f"{k}: {v}" for k, v in sorted(years.items())),
             "- Symptoms: " + ", ".join(f"{v} {k}" for k, v in sym.most_common()),
             f"- Caught by one of {d}'s own property tests (up to 100000 cases): {len(caught)} of {n}"
             + (f" (configured counts of the catching properties: {', '.join(map(str, cfg))})" if cfg else ""),
             "",
             f"Every bug is strict: a Rust test that the upstream fix added or changed fails with",
             f"the injection and passes on clean {tag} (both in two runs), and triage labels the",
             "fix a bug fix. The oracle is that test (`oracle.json`).", "",
             "## Use", "",
             f"    bin/setup.sh /tmp/{d}                 # {tag} + the Marauders variants + Cargo.lock",
             f"    cd /tmp/{d}",
             f"    marauders set --path . --variant {d.replace('-', '_')}_<id>   # or: bin/apply.sh <id> <tree>",
             f"    bin/check-test.sh <id> /tmp/{d}       # 1 = an oracle test fails",
             f"    bin/check-pbt.sh /tmp/{d} out.jsonl  # per-property failure rates (etna-mode runner)",
             f"    marauders unset --path . --variant {d.replace('-', '_')}_<id>", "",
             f"Builds use stable Rust (1.100) with the shipped Cargo.lock and `cargo test --tests {t.meta['features']}`"
             + (f" in `{t.meta['subdir']}/`" if t.meta.get("subdir") else "") + ".", "",
             "## Per bug (bugs/<id>/)", "",
             "- injection.patch (also patches/" + d.replace('-', '_') + "_<id>.patch)",
             "- meta.json: fix commit, date, subject, references, first release containing the fix,",
             "  provenance, labels (kind, symptom), injected and fix files, locality, anchor",
             "- oracle.json: the upstream tests that fail",
             "- pbt.json: the property-test measurement (which of the crate's properties catch the",
             "  bug, their configured case counts, per-case failure rates, and the chance one suite",
             "  run catches it at the configured counts and at 10 to 100000 cases)",
             "- RATIONALE.md (adapted only)", "",
             f"The id is the first 12 hex digits of the fix's commit in {url}.", ""]
    (w / "README.md").write_text("\n".join(lines))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    made = []
    for line in open(TARGETS):
        if line.startswith("#") or not line.strip():
            continue
        r = export_target(line.split("\t")[0], OUT)
        if r:
            made.append(r)
            print(r)
    tool = OUT / "tool"
    if tool.exists():
        shutil.rmtree(tool)
    tool.mkdir()
    for f in TOOL_FILES:
        shutil.copy(Path(__file__).parent / f, tool / f)
    (OUT / "summary.json").write_text(json.dumps(made, indent=1))


if __name__ == "__main__":
    main()
