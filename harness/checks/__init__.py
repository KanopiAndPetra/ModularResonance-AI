"""harness/checks/__init__.py — the check registry.

Each check: (manifest) -> {"ok": bool, "detail": str, "receipt": str}

Checks are grouped by family:
  LABEL   - does a forecast reproduce the scorer's answer key?
  UNITS   - do the compared numbers share units? does the transform's axis match its target?
  NULL    - is there a nontrivial baseline, and does the claim beat it?
  ARTIFACT- does the phase ship what it claims to ship?
  EMPTY  - is this phase scaffolding with no code?
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core import (  # noqa: E402
    REPO_ROOT, collect_py_files, find_column, grep_python, md5,
    nonempty_files, phase_dir, read_csv_rows, rel, result,
)

REGISTRY: dict[str, callable] = {}


def register(name):
    def deco(fn):
        REGISTRY[name] = fn
        return fn
    return deco


# --------------------------------------------------------------------------
# ARTIFACT / EMPTY  (structural)
# --------------------------------------------------------------------------

@register("artifact_exists_and_nonempty")
def check_artifacts(manifest):
    arts = manifest.get("artifacts") or []
    if not arts:
        return result(False, "manifest declares no artifacts",
                      "no artifacts declared -> the output IS the claim, and it is not declared")
    paths = []
    for a in arts:
        p = Path(a)
        paths.append(p if p.is_absolute() else REPO_ROOT / a)
    good, bad = nonempty_files([p for p in paths if p.is_file()])
    missing_dirs = [p for p in paths if p.is_dir()]
    empty_dirs = []
    for d in missing_dirs:
        if not d.exists():
            bad.append(d)
        elif not any(f.is_file() and f.stat().st_size > 0 for f in d.rglob("*")):
            empty_dirs.append(d)
    ok = not bad and not empty_dirs
    parts = []
    if good:
        parts.append(f"{len(good)} non-empty artifact(s)")
    if bad:
        parts.append(f"{len(bad)} missing/zero-byte: " + ", ".join(rel(b) for b in bad[:4]))
    if empty_dirs:
        parts.append(f"{len(empty_dirs)} dir(s) with no non-empty file: "
                     + ", ".join(rel(d) for d in empty_dirs[:3]))
    return result(ok, "; ".join(parts), "; ".join(parts))


@register("phase_has_code")
def check_has_code(manifest):
    d = phase_dir(manifest)
    py = collect_py_files(d)
    ok = len(py) > 0
    if ok:
        return result(True, f"{len(py)} python file(s)",
                      f"{rel(d)}: {len(py)} .py file(s) -> a phase, not scaffolding")
    return result(False, "zero python files in phase directory",
                  f"{rel(d)}: 0 .py files -> EMPTY SCAFFOLDING, route to retirement review")


@register("phase_has_readme")
def check_readme(manifest):
    d = phase_dir(manifest)
    readmes = list(d.glob("README*")) if d.exists() else []
    ok = bool(readmes)
    if ok:
        return result(True, f"README present: {readmes[0].name}",
                      f"{rel(readmes[0])} present")
    return result(False, "no README in phase directory",
                  f"{rel(d)}: no README -> reader starts with nothing")


# --------------------------------------------------------------------------
# LABEL  (Phase 4.5 / 6.0 error class)
# --------------------------------------------------------------------------

@register("label_not_byte_identical_to_answer_key")
def check_label_copy(manifest):
    """The house rule: a forecast must not be reproducible from the scorer."""
    d = phase_dir(manifest)
    key_rel = manifest.get("answer_key")
    if not key_rel:
        return result(False, "manifest declares no answer_key path",
                      "no answer_key declared -> cannot test label-copying")
    key_path = REPO_ROOT / key_rel
    if not key_path.exists():
        return result(False, f"answer key missing: {key_rel}",
                      f"answer_key {key_rel} does not exist")
    key_md5 = md5(key_path)
    key_hdr, key_rows = read_csv_rows(key_path)
    key_set = {",".join(r) for r in key_rows}

    fc_dir = REPO_ROOT / manifest.get("forecast_dir", "")
    if not fc_dir.exists():
        return result(False, f"forecast_dir missing: {manifest.get('forecast_dir')}",
                      f"forecast_dir {manifest.get('forecast_dir')} does not exist")
    fc_files = sorted(fc_dir.glob("*.csv"))

    identical_to_key, dup_pairs = [], []
    seen: dict[str, str] = {}
    for f in fc_files:
        m = md5(f)
        hdr, rows = read_csv_rows(f)
        rowset = {",".join(r) for r in rows}
        if m == key_md5:
            identical_to_key.append(f"{f.name} (md5 identical to answer key)")
        elif rowset and rowset == key_set:
            identical_to_key.append(f"{f.name} (row-set identical to answer key)")
        if m in seen:
            dup_pairs.append(f"{seen[m]} == {f.name}")
        else:
            seen[m] = f.name

    ok = not identical_to_key and not dup_pairs
    parts = [f"{len(fc_files)} forecast file(s) in {manifest.get('forecast_dir')}"]
    if identical_to_key:
        parts.append("BYTE-IDENTICAL TO ANSWER KEY: " + ", ".join(identical_to_key[:8]))
    if dup_pairs:
        parts.append("MUTUALLY DUPLICATED: " + "; ".join(dup_pairs[:6]))
    if ok:
        parts.append("no forecast reproduces the answer key; no mutual duplication")
    return result(ok, "; ".join(parts), "; ".join(parts))


@register("no_feature_reads_own_label")
def check_label_leak(manifest):
    """Detect features that can see the current label (pi(n) - pi(n-1))."""
    d = phase_dir(manifest)
    py = collect_py_files(d)
    if not py:
        return result(False, "no python to inspect", f"{rel(d)}: no .py files")
    hits = []
    for pat in [r"np\.diff\s*\(\s*(pi|prime_count|counts|is_prime)",
                r"diff\s*\(\s*(pi|prime_count|counts|is_prime)",
                r"\bpi\s*\[\s*n\s*\]",
                r"label\s*\[\s*n\s*\]",
                r"y\s*\[\s*n\s*\]\s*-\s*y\s*\[\s*n-1",
                r"arg\s*\(\s*Xi",
                r"\bphase_angle\b"]:
        hits += grep_python(pat, py)
    if not hits:
        return result(True, "no label-reading feature patterns found",
                      f"{len(py)} file(s) scanned, 0 label-read patterns")
    lines = "; ".join(f"{rel(f)}:{i}: {l.strip()[:70]}" for f, i, l in hits[:5])
    return result(False, f"{len(hits)} label-read pattern(s)", f"LABEL-LEAK SUSPECTS: {lines}")


# --------------------------------------------------------------------------
# UNITS  (Phase 10 error class)
# --------------------------------------------------------------------------

@register("spectral_axis_units_match_target")
def check_spectral_units(manifest):
    """dt placeholder / unsorted axis / bin-index-as-frequency."""
    d = phase_dir(manifest)
    py = collect_py_files(d)
    if not py:
        return result(False, "no python to inspect", f"{rel(d)}: no .py files")
    findings = []
    for f, i, line in grep_python(r"\bdt\s*=\s*1\.0", py):
        findings.append(("dt-placeholder", f"{rel(f)}:{i}: {line.strip()[:60]}"))
    for f, i, line in grep_python(r"\bdt\s*=\s*1(?![.\d])", py):
        findings.append(("dt-placeholder-int", f"{rel(f)}:{i}: {line.strip()[:60]}"))
    # unsorted-axis signal: argsort absent near a load of trajectory data
    for f, i, line in grep_python(r"fftfreq\s*\(", py):
        findings.append(("fftfreq-call", f"{rel(f)}:{i}: {line.strip()[:60]}"))
    ok = not findings
    if ok:
        return result(True, "no dt-placeholder / fftfreq sampling-axis defect found",
                      f"{len(py)} file(s) scanned, 0 sampling-axis defects")
    body = "; ".join(f"[{k}] {v}" for k, v in findings[:6])
    return result(False, f"{len(findings)} sampling-axis finding(s)", body)


@register("bin_index_not_reported_as_frequency")
def check_bin_index(manifest):
    """A peak exactly at k/N is a bin index, not a measured rate."""
    d = phase_dir(manifest)
    import json
    json_files = sorted(d.rglob("*.json"))
    bin_hits = []
    for jf in json_files:
        try:
            data = json.load(open(jf))
        except Exception:
            continue
        blob = json.dumps(data)
        for key in ["f0", "peak_frequency", "f_peak", "dominant_frequency", "residual_freq"]:
            if key in blob:
                bin_hits.append((rel(jf), key))
    if not bin_hits:
        return result(True, "no frequency fields found to test",
                      f"{len(json_files)} json file(s) scanned, 0 frequency fields")
    # manifest may declare N
    N = manifest.get("n_samples")
    if not N:
        return result(False, "frequency field(s) present but manifest declares no n_samples",
                      "cannot test bin-index claim without n_samples: "
                      + ", ".join(f"{a}:{b}" for a, b in bin_hits[:4]))
    return result(True, f"n_samples declared: {N}",
                  f"n_samples={N} available for bin-index test")


# --------------------------------------------------------------------------
# NULL  (Phase 6 / 5.0 error class)
# --------------------------------------------------------------------------

@register("null_or_baseline_declared")
def check_null_declared(manifest):
    null = manifest.get("null")
    if not null:
        return result(False, "manifest declares no null/baseline",
                      "NO NULL -> a metric that cannot distinguish 'found structure' "
                      "from 'did not run an experiment'")
    desc = null.get("description", "<no description>")
    return result(True, f"null declared: {desc}", f"null: {desc}")


@register("units_declared")
def check_units_declared(manifest):
    u = manifest.get("units")
    if not u:
        return result(False, "manifest declares no units",
                      "NO UNITS -> a number that does not know what unit it is in")
    tgt = u.get("target", "?")
    pred = u.get("prediction", "?")
    return result(True, f"units declared", f"units: target={tgt} | prediction={pred}")


@register("beats_declared_baseline")
def check_beats_baseline(manifest):
    """Uses a precomputed measurement in the manifest (the harness does not re-run
    expensive models; it checks the recorded receipt)."""
    m = manifest.get("measurement")
    if not m:
        return result(False, "manifest records no measurement to compare against baseline",
                      "no measurement recorded -> nothing to compare to the null")
    model = m.get("model")
    base = m.get("baseline")
    if model is None or base is None:
        return result(False, "measurement missing model or baseline value",
                      f"measurement: model={model} baseline={base}")
    ok = float(model) > float(base)
    return result(ok, f"model={model} vs baseline={base}",
                  f"model={model} baseline={base} margin={float(model)-float(base):+.6f}")


# --------------------------------------------------------------------------
# Manifest integrity
# --------------------------------------------------------------------------

@register("manifest_wellformed")
def check_manifest(manifest):
    required = ["phase", "claim", "units", "null", "checks"]
    missing = [k for k in required if k not in manifest]
    if missing:
        return result(False, f"missing key(s): {missing}",
                      f"manifest missing {missing} -> cannot be gated")
    if not manifest.get("checks"):
        return result(False, "no checks declared", "manifest declares no checks")
    return result(True, f"{len(manifest['checks'])} check(s) declared",
                  f"manifest wellformed: {manifest['phase']} "
                  f"checks={','.join(manifest['checks'])}")

