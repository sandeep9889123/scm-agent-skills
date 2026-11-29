#!/usr/bin/env python3
"""Zip every skill folder for upload to tools that accept skill packages (for example Claude on the web or
ChatGPT where your plan offers Skills), plus one bundle with everything for Projects and Custom GPT knowledge.

Output (git-ignored):
  dist/skills/<skill-name>.zip        one self-contained skill each (SKILL.md at the zip root folder)
  dist/scm-agent-skills-knowledge.zip all SKILL.md files, templates, checklists, prompts and docs, for knowledge upload

Usage:  python tools/package_skills.py
"""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"


def main():
    (DIST / "skills").mkdir(parents=True, exist_ok=True)
    count = 0
    for skill_md in sorted(ROOT.glob("scm-*/skills/*/SKILL.md")):
        sdir = skill_md.parent
        out = DIST / "skills" / f"{sdir.name}.zip"
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(sdir.rglob("*")):
                if f.is_file() and "__pycache__" not in f.parts:
                    z.write(f, Path(sdir.name) / f.relative_to(sdir))
        count += 1
    bundle = DIST / "scm-agent-skills-knowledge.zip"
    with zipfile.ZipFile(bundle, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(ROOT.glob("scm-*/skills/*/**/*.md")) + sorted(ROOT.glob("scm-*/commands/*.md")) + sorted(ROOT.glob("docs/**/*.md")) + [ROOT / "AGENTS.md"]:
            if f.exists():
                z.write(f, f.relative_to(ROOT))
    print(f"{count} skill zips in {DIST / 'skills'}; knowledge bundle {bundle.name}")


if __name__ == "__main__":
    main()
