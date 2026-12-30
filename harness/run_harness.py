#!/usr/bin/env python3
"""harness/run_harness.py — the gate for ModularResonance-AI.

Usage:
    /opt/homebrew/bin/python3 harness/run_harness.py
    /opt/homebrew/bin/python3 harness/run_harness.py --phase Phase6_Benchmarking
    /opt/homebrew/bin/python3 harness/run_harness.py --json
    /opt/homebrew/bin/python3 harness/run_harness.py --list-phases

Exit code 0 = every gated phase passed. Exit code 1 = at least one failure.

The runner NEVER modifies the project tree. It writes only harness/report.json.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from checks import REGISTRY  # noqa: E402
from core import HARNESS_DIR, REPO_ROOT, load_manifests, manifest_path  # noqa: E402

REQUIRED_KEYS = ["phase", "claim", "units", "null", "checks"]


def run_manifest(manifest: dict) -> dict:
    name = manifest.get("phase", "<unknown>")
    declared = manifest.get("checks") or []
    results = []

    # manifest integrity is always checked
    results.append(("manifest_wellformed", REGISTRY["manifest_wellformed"](manifest)))

    for cname in declared:
        fn = REGISTRY.get(cname)
        if fn is None:
            results.append((cname, {
                "ok": False,
                "detail": f"check '{cname}' is not registered",
                "receipt": f"UNKNOWN CHECK '{cname}' -> cannot be gated",
            }))
            continue
        try:
            results.append((cname, fn(manifest)))
        except Exception as e:  # a crashing check is a finding, not a pass
            results.append((cname, {
                "ok": False,
                "detail": f"check raised {type(e).__name__}: {e}",
                "receipt": f"CHECK CRASHED {cname}: {type(e).__name__}: {e}",
            }))

    failed = [r for r in results if not r[1]["ok"]]
    return {
        "phase": name,
        "claim": manifest.get("claim", ""),
        "gated": bool(declared) and not failed,
        "n_checks": len(results),
        "n_failed": len(failed),
        "results": [{"check": c, **r} for c, r in results],
    }


def inventory() -> list[dict]:
    """Every phase directory in the repo, even those with no manifest."""
    inv = []
    for d in sorted(REPO_ROOT.glob("Phase*")):
        if not d.is_dir():
            continue
        py = sorted(d.rglob("*.py"))
        readme = sorted(d.glob("README*"))
        mp = HARNESS_DIR / "manifests" / f"{d.name}.json"
        inv.append({
            "phase": d.name,
            "n_py": len(py),
            "n_readme": len(readme),
            "has_manifest": mp.exists(),
            "py_bytes": sum(p.stat().st_size for p in py),
        })
    return inv


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", help="run only this phase")
    ap.add_argument("--json", action="store_true", help="emit JSON only")
    ap.add_argument("--list-phases", action="store_true")
    ap.add_argument("--all", action="store_true",
                    help="also inventory phases with no manifest")
    args = ap.parse_args()

    if args.list_phases:
        for m in load_manifests():
            print(f"{m.get('phase')}\t{m.get('claim','')[:90]}")
        return 0

    manifests = load_manifests()
    if args.phase:
        manifests = [m for m in manifests if m.get("phase") == args.phase]
        if not manifests:
            print(f"no manifest for {args.phase}", file=sys.stderr)
            return 2

    t0 = time.time()
    reports = [run_manifest(m) for m in manifests]
    elapsed = time.time() - t0

    inv = inventory()
    total_checks = sum(r["n_checks"] for r in reports)
    total_failed = sum(r["n_failed"] for r in reports)

    out = {
        "generated": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "elapsed_sec": round(elapsed, 3),
        "n_manifests": len(reports),
        "total_checks": total_checks,
        "total_failed": total_failed,
        "gated_pass": sum(1 for r in reports if r["gated"]),
        "reports": reports,
        "inventory": inv,
    }

    report_path = HARNESS_DIR / "report.json"
    report_path.write_text(json.dumps(out, indent=2))

    if args.json:
        print(json.dumps(out, indent=2))
    else:
        print("=" * 78)
        print("MODULARRESONANCE-AI HARNESS")
        print(f"generated {out['generated']}   elapsed {out['elapsed_sec']}s")
        print("=" * 78)
        for r in reports:
            head = "PASS" if r["gated"] else "FAIL"
            print(f"\n[{head}] {r['phase']}  ({r['n_checks']-r['n_failed']}/{r['n_checks']} checks passed)")
            print(f"       claim: {r['claim'][:100]}")
            for c in r["results"]:
                mark = "  ok " if c["ok"] else "  XX "
                print(f"   {mark}{c['check']}: {c['detail'][:150]}")
                if not c["ok"]:
                    print(f"        receipt: {c['receipt'][:400]}")
        print("\n" + "=" * 78)
        print(f"TOTAL: {out['total_checks']} checks, {out['total_failed']} failed, "
              f"{out['gated_pass']}/{out['n_manifests']} phases gated")
        print(f"report: {report_path}")
        print("=" * 78)

    return 1 if total_failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

