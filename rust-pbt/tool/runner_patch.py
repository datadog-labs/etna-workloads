#!/usr/bin/env python3
"""Make an "etna mode" copy of a proptest or quickcheck release.

With ETNA_PBT_LOG unset the copy behaves exactly like upstream. With it set,
every property run ignores its configured count and instead:
  - runs up to ETNA_PBT_CASES new cases (default 100000) or ETNA_PBT_TIME_MS
    of wall clock (default 30000), whichever comes first,
  - keeps going after failures (no shrinking, no failure persistence) and stops
    early once ETNA_PBT_MAX_FAILS failures were seen (default 200),
  - seeds its RNG from ETNA_PBT_SEED + the test's thread name + source file,
  - appends one JSON line per run to ETNA_PBT_LOG with the configured count,
    cases run, failure count and the indices of the first failing cases.
Persisted regression seeds (proptest-regressions) are replayed first and
reported separately.

usage: runner_patch.py <orig-crate-dir> <out-dir> [--version X.Y.Z]
"""
import re, shutil, sys
from pathlib import Path

COMMON_RS = r'''
// ---- etna mode (added for the PBT test-count study) ----
#[allow(dead_code)]
pub(crate) mod etna {
    use std::io::Write;
    #[allow(unused_imports)]
    use std::{string::{String, ToString}, vec::Vec, format};
    pub struct Cfg { pub cases: u64, pub time_ms: u64, pub max_fails: u64, pub seed: u64, pub log: String }
    fn num(k: &str, d: u64) -> u64 {
        std::env::var(k).ok().and_then(|v| v.replace('_', "").parse().ok()).unwrap_or(d)
    }
    pub fn enabled() -> bool { std::env::var_os("ETNA_PBT_LOG").is_some() }
    pub fn cfg() -> Option<Cfg> {
        let log = std::env::var("ETNA_PBT_LOG").ok()?;
        Some(Cfg { cases: num("ETNA_PBT_CASES", 100_000), time_ms: num("ETNA_PBT_TIME_MS", 30_000),
                   max_fails: num("ETNA_PBT_MAX_FAILS", 200), seed: num("ETNA_PBT_SEED", 0), log })
    }
    pub fn test_name() -> String {
        std::thread::current().name().unwrap_or("?").to_string()
    }
    fn fnv(h: &mut u64, s: &[u8]) { for b in s { *h ^= *b as u64; *h = h.wrapping_mul(0x100000001b3); } }
    std::thread_local!(static CALLS: std::cell::Cell<u64> = std::cell::Cell::new(0));
    /// (seed64, call index within this thread)
    pub fn seed_for(cfg: &Cfg, src: &str) -> (u64, u64) {
        let call = CALLS.with(|c| { let v = c.get(); c.set(v + 1); v });
        let mut h = 0xcbf29ce484222325u64;
        fnv(&mut h, &cfg.seed.to_le_bytes());
        fnv(&mut h, test_name().as_bytes());
        fnv(&mut h, src.as_bytes());
        fnv(&mut h, &call.to_le_bytes());
        (h, call)
    }
    pub fn splitmix(mut x: u64, out: &mut [u8]) {
        for chunk in out.chunks_mut(8) {
            x = x.wrapping_add(0x9e3779b97f4a7c15);
            let mut z = x;
            z = (z ^ (z >> 30)).wrapping_mul(0xbf58476d1ce4e5b9);
            z = (z ^ (z >> 27)).wrapping_mul(0x94d049bb133111eb);
            z ^= z >> 31;
            let b = z.to_le_bytes();
            chunk.copy_from_slice(&b[..chunk.len()]);
        }
    }
    pub struct Stats { pub n: u64, pub fails: u64, pub first: Vec<u64>, pub rejects: u64, pub panics: u64 }
    impl Stats {
        pub fn new() -> Self { Stats { n: 0, fails: 0, first: Vec::new(), rejects: 0, panics: 0 } }
        pub fn fail(&mut self) { if self.first.len() < 20 { self.first.push(self.n); } self.fails += 1; self.n += 1; }
    }
    fn esc(s: &str) -> String { s.replace('\\', "\\\\").replace('"', "\\\"") }
    #[allow(clippy::too_many_arguments)]
    pub fn report(cfg: &Cfg, fw: &str, src: &str, call: u64, configured: u64, configured_max: u64,
                  st: &Stats, ms: u128, persisted_n: u64, persisted_fails: u64, stop: &str) {
        let line = format!(
            "{{\"fw\":\"{}\",\"test\":\"{}\",\"src\":\"{}\",\"call\":{},\"configured\":{},\"configured_max\":{},\"seed\":{},\"n\":{},\"fails\":{},\"first_fails\":{:?},\"rejects\":{},\"ms\":{},\"persisted_n\":{},\"persisted_fails\":{},\"stop\":\"{}\"}}\n",
            fw, esc(&test_name()), esc(src), call, configured, configured_max, cfg.seed, st.n, st.fails, st.first,
            st.rejects, ms, persisted_n, persisted_fails, stop);
        if let Ok(mut f) = std::fs::OpenOptions::new().create(true).append(true).open(&cfg.log) {
            let _ = f.write_all(line.as_bytes());
        }
    }
}
'''

PROPTEST_IMPL = r'''
// ---- etna mode runner ----
impl TestRunner {
    fn etna_run<S: Strategy>(
        &mut self,
        strategy: &S,
        test: &impl Fn(S::Value) -> TestCaseResult,
        cfg: crate::test_runner::etna::Cfg,
    ) -> TestRunResult<S> {
        use crate::test_runner::etna;
        #[allow(unused_imports)]
        use std::{string::ToString, vec::Vec};
        let start = std::time::Instant::now();
        let src = self.config.source_file.unwrap_or("").to_string();
        let configured = self.config.cases as u64;
        let persisted: Vec<PersistedSeed> = self
            .config
            .failure_persistence
            .as_ref()
            .map(|f| f.load_persisted_failures2(self.config.source_file))
            .unwrap_or_default();
        let persisted_n = persisted.len() as u64;
        let mut persisted_fails = 0u64;
        let run_case = |runner: &mut TestRunner| -> Option<Option<bool>> {
            // None: generation aborted; Some(None): reject; Some(Some(ok))
            let tree = match strategy.new_tree(runner) { Ok(t) => t, Err(_) => return None };
            let v = tree.current();
            let r = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| test(v)));
            let dbg = std::env::var_os("ETNA_PBT_DEBUG").is_some();
            Some(match r {
                Ok(Ok(())) => Some(true),
                Ok(Err(TestCaseError::Reject(_))) => None,
                Ok(Err(TestCaseError::Fail(why))) => { if dbg { std::eprintln!("ETNA fail: {}", why); } Some(false) }
                Err(_) => { if dbg { std::eprintln!("ETNA panic"); } Some(false) }
            })
        };
        for PersistedSeed(s) in persisted {
            self.rng.set_seed(s);
            if let Some(Some(false)) = run_case(self) { persisted_fails += 1; }
        }
        let (seed, call) = etna::seed_for(&cfg, &src);
        let mut bytes = [0u8; 32];
        etna::splitmix(seed, &mut bytes);
        self.rng = crate::test_runner::rng::TestRng::from_seed(crate::test_runner::rng::RngAlgorithm::ChaCha, &bytes);
        let mut st = etna::Stats::new();
        let stop;
        loop {
            if st.n >= cfg.cases { stop = "cases"; break; }
            if start.elapsed().as_millis() as u64 >= cfg.time_ms { stop = "time"; break; }
            if st.fails >= cfg.max_fails { stop = "fails"; break; }
            if st.rejects > 100 * cfg.cases.max(1000) { stop = "rejects"; break; }
            match run_case(self) {
                None => { stop = "gen_abort"; break; }
                Some(None) => st.rejects += 1,
                Some(Some(true)) => st.n += 1,
                Some(Some(false)) => st.fail(),
            }
        }
        etna::report(&cfg, "proptest", &src, call, configured, 0, &st,
                     start.elapsed().as_millis(), persisted_n, persisted_fails, stop);
        Ok(())
    }
}
'''


def patch_proptest(d: Path):
    mod = d / "src/test_runner/mod.rs"
    t = mod.read_text()
    t += COMMON_RS
    mod.write_text(t)
    r = d / "src/test_runner/runner.rs"
    t = r.read_text()
    # 1. no forking in etna mode
    t, n = re.subn(r"if self\.config\.fork\(\) \{", "if self.config.fork() && !crate::test_runner::etna::enabled() {", t, count=1)
    assert n == 1, "fork anchor"
    # 2. early branch in run_in_process_with_replay
    m = re.search(r"fn run_in_process_with_replay<S: Strategy>\([^{]*\{\n", t, re.S)
    assert m, "replay anchor"
    t = t[:m.end()] + "        if let Some(cfg) = crate::test_runner::etna::cfg() {\n            return self.etna_run(strategy, &test, cfg);\n        }\n" + t[m.end():]
    t += PROPTEST_IMPL
    r.write_text(t)


QC_QUICKTEST = r'''
        if let Some(cfg) = crate::tester::etna::cfg() {
            use crate::tester::etna;
            let start = std::time::Instant::now();
            let (seed, call) = etna::seed_for(&cfg, "");
            let size = self.RNGFIELD.size();
            self.RNGFIELD = Gen::etna_seeded(size, seed);
            let mut st = etna::Stats::new();
            let stop;
            loop {
                if st.n >= cfg.cases { stop = "cases"; break; }
                if start.elapsed().as_millis() as u64 >= cfg.time_ms { stop = "time"; break; }
                if st.fails >= cfg.max_fails { stop = "fails"; break; }
                if st.rejects > 100 * cfg.cases.max(1000) { stop = "rejects"; break; }
                match f.result(&mut self.RNGFIELD) {
                    TestResult { status: Pass, .. } => st.n += 1,
                    TestResult { status: Discard, .. } => st.rejects += 1,
                    TestResult { status: Fail, .. } => st.fail(),
                }
            }
            etna::report(&cfg, "quickcheck", "", call, self.tests, self.max_tests, &st,
                         start.elapsed().as_millis(), 0, 0, stop);
            return Ok(st.n);
        }
'''


def patch_quickcheck(d: Path):
    t = (d / "src/tester.rs").read_text()
    m = re.search(r"pub fn quicktest<A>\(&mut self, f: A\) -> Result<u64, TestResult>\s*where\s*A: Testable,\s*\{\n", t)
    assert m, "quicktest anchor"
    field = "gen" if re.search(r"^\s*gen: Gen,", t, re.M) else "rng"
    t = t[:m.end()] + QC_QUICKTEST.replace("RNGFIELD", field) + t[m.end():]
    t, n = re.subn(r"shrink_failure\(g, self_, a\)\.unwrap_or\(r\)",
                   "if crate::tester::etna::enabled() { r } else { shrink_failure(g, self_, a).unwrap_or(r) }", t)
    if n == 0:  # 1.1.0 inlines the shrink loop
        t, n = re.subn(r"if r\.is_failure\(\) \{(\s*let mut a = a\.shrink\(\);)",
                       r"if r.is_failure() && !crate::tester::etna::enabled() {\1", t)
    assert n == 1, "shrink anchor"
    t += COMMON_RS
    (d / "src/tester.rs").write_text(t)
    a = (d / "src/arbitrary.rs").read_text()
    m = re.search(r"impl Gen \{\n", a)
    assert m, "Gen impl anchor"
    a = a[:m.end()] + "    #[doc(hidden)]\n    pub(crate) fn etna_seeded(size: usize, seed: u64) -> Gen {\n        use rand::SeedableRng;\n        Gen { rng: rand::rngs::SmallRng::seed_from_u64(seed), size }\n    }\n" + a[m.end():]
    (d / "src/arbitrary.rs").write_text(a)


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    version = sys.argv[sys.argv.index("--version") + 1] if "--version" in sys.argv else None
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(src, out)
    # cargo package normalised manifests are fine to build from
    if (out / "src/test_runner/runner.rs").exists():
        patch_proptest(out)
    elif (out / "src/tester.rs").exists():
        patch_quickcheck(out)
    else:
        sys.exit("unknown crate")
    # a path dependency is not lint-capped: relax crate-level deny/forbid
    lib = out / "src/lib.rs"
    lt = lib.read_text()
    lt = re.sub(r"(?m)^#!\[(forbid|deny)\(", "#![warn(", lt)
    lib.write_text(lt)
    if version:
        ct = out / "Cargo.toml"
        t = ct.read_text()
        t = re.sub(r'(?m)^version = "[^"]+"', f'version = "{version}"', t, count=1)
        ct.write_text(t)
    print(out)


if __name__ == "__main__":
    main()
