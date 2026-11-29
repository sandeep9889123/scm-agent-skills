#!/usr/bin/env python3
"""Copy every skill script into scm-connectors/server/calc so the connector plugin is self-contained.

Skill scripts are the single source of truth. Plugins install from git sub-directories, so the
connector cannot import from sibling plugins at runtime; it carries byte-identical copies instead.
validate_plugins.py fails if a copy drifts from its source.

Usage:  python tools/sync_calc.py [--check]
"""
import argparse
import filecmp
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CALC = ROOT / "scm-connectors" / "server" / "calc"


def sources():
    return sorted(p for p in ROOT.glob("scm-*/skills/*/scripts/*.py"))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="report drift without copying")
    a = ap.parse_args()
    CALC.mkdir(parents=True, exist_ok=True)
    drift = []
    names = set()
    for src in sources():
        if src.name in names:
            sys.exit(f"duplicate script name {src.name}; script names must be unique across skills")
        names.add(src.name)
        dst = CALC / src.name
        if not dst.exists() or not filecmp.cmp(src, dst, shallow=False):
            drift.append(src.relative_to(ROOT))
            if not a.check:
                shutil.copy2(src, dst)
    stale = [p.name for p in CALC.glob("*.py") if p.name not in names]
    if a.check:
        if drift or stale:
            print("drift:", [str(d) for d in drift], "stale:", stale)
            sys.exit(1)
        print(f"calc in sync ({len(names)} modules)")
        return
    for name in stale:
        (CALC / name).unlink()
    print(f"synced {len(drift)} changed of {len(names)} modules; removed {len(stale)} stale")


if __name__ == "__main__":
    main()
