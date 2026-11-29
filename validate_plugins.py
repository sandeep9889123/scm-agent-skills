#!/usr/bin/env python3
"""Structural and policy validator for scm-agent-skills. Standard library only. Exit code 1 on any error.

Checks
  marketplaces      both marketplaces list every plugin folder; manifests are valid JSON with matching names
  skills            SKILL.md frontmatter (name = folder, description 1 to 1024 chars), required governance
                    sections, template, checklist, prompts and evals present; 3 eval cases of the 3 types
  scripts           referenced script exists; script names unique; connector copies identical to sources
  evals             script_check expectations reproduce exactly (scripts and eval numbers cannot drift)
  commands, agents  frontmatter present; referenced skills exist
  house style       no em dash or en dash characters in repository text files
  public boundary   no solution catalog, evidence register or component IDs from the private source workbooks
"""
import filecmp
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ERRORS, WARN = [], []
REQUIRED_SKILL_SECTIONS = ["## When to use", "## Inputs", "## Method", "## Governance (always on)", "### Claim labels",
                           "### Approval gates", "STATUS: PENDING HUMAN APPROVAL", "### When tools or data are missing", "## Output"]
TEXT_EXT = {".md", ".py", ".json", ".toml", ".yml", ".yaml", ".csv", ".txt"}
PRIVATE_ID = re.compile(r"\b(SOL-\d{3}|EV-\d{3}|PRC-\d{7}|AIO-\d{4})\b")


def err(msg):
    ERRORS.append(msg)


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    out = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            v = v.strip()
            if v.startswith('"'):
                try:
                    v = json.loads(v)
                except json.JSONDecodeError:
                    err(f"bad quoted value for {k}")
            out[k.strip()] = v
    return out


def plugins():
    return sorted(p for p in ROOT.glob("scm-*") if p.is_dir())


def check_marketplaces():
    names = {p.name for p in plugins()}
    for path in (ROOT / ".claude-plugin/marketplace.json", ROOT / ".agents/plugins/marketplace.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            err(f"{path.relative_to(ROOT)}: {e}")
            continue
        listed = {p["name"] for p in data["plugins"]}
        if listed != names:
            err(f"{path.relative_to(ROOT)} lists {sorted(listed)} but plugin folders are {sorted(names)}")
    for p in plugins():
        for mf in (p / ".claude-plugin/plugin.json", p / ".codex-plugin/plugin.json"):
            try:
                if json.loads(mf.read_text(encoding="utf-8"))["name"] != p.name:
                    err(f"{mf.relative_to(ROOT)}: name mismatch")
            except Exception as e:  # noqa: BLE001
                err(f"{mf.relative_to(ROOT)}: {e}")


def check_skills():
    names, script_names = set(), {}
    for skill_md in sorted(ROOT.glob("scm-*/skills/*/SKILL.md")):
        d = skill_md.parent
        rel = d.relative_to(ROOT)
        text = skill_md.read_text(encoding="utf-8")
        fm = frontmatter(text)
        if not fm:
            err(f"{rel}: missing frontmatter")
            continue
        if fm.get("name") != d.name:
            err(f"{rel}: frontmatter name '{fm.get('name')}' != folder")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", d.name) or len(d.name) > 64:
            err(f"{rel}: skill name must be lowercase-hyphenated, max 64 chars")
        desc = fm.get("description", "")
        if not 1 <= len(desc) <= 1024:
            err(f"{rel}: description length {len(desc)}")
        if d.name in names:
            err(f"{rel}: duplicate skill name")
        names.add(d.name)
        for s in REQUIRED_SKILL_SECTIONS:
            if s not in text:
                err(f"{rel}: missing '{s}'")
        if len(text.split()) > 3500:
            WARN.append(f"{rel}: SKILL.md is long ({len(text.split())} words)")
        for f in ("assets/template.md", "references/checklist.md", "references/prompts.md", "evals/cases.json"):
            if not (d / f).exists():
                err(f"{rel}: missing {f}")
        for sc in (d / "scripts").glob("*.py") if (d / "scripts").exists() else []:
            if sc.name in script_names:
                err(f"{rel}: script name {sc.name} also used by {script_names[sc.name]}")
            script_names[sc.name] = rel
            if f"scripts/{sc.name}" not in text:
                err(f"{rel}: script {sc.name} not documented in SKILL.md")
        if (d / "evals/cases.json").exists():
            check_cases(d, json.loads((d / "evals/cases.json").read_text(encoding="utf-8")))
    calc = ROOT / "scm-connectors/server/calc"
    for name, rel in script_names.items():
        src = ROOT / rel / "scripts" / name
        if not (calc / name).exists() or not filecmp.cmp(src, calc / name, shallow=False):
            err(f"connector copy of {name} is missing or differs: run python tools/sync_calc.py")
    for stale in calc.glob("*.py"):
        if stale.name not in script_names:
            err(f"stale connector module {stale.name}")
    return names


def check_cases(d, data):
    rel = d.relative_to(ROOT)
    types = [c.get("type") for c in data.get("cases", [])]
    if sorted(types) != ["computation", "governance", "missing-data"]:
        err(f"{rel}: eval case types {types}")
    for c in data.get("cases", []):
        sc = c.get("script_check")
        if not sc:
            continue
        try:
            out = json.loads(subprocess.check_output([sys.executable, str(d / sc["script"])] + sc["args"], text=True, cwd=d))
        except Exception as e:  # noqa: BLE001
            err(f"{rel}: script_check failed to run: {e}")
            continue
        for jp in sc["json_paths"]:
            obj = out
            for part in jp["path"].split("."):
                obj = obj[int(part)] if isinstance(obj, list) else obj[part]
            if obj != jp["value"]:
                err(f"{rel}: eval expectation {jp['path']} = {jp['value']} but script gives {obj}")


def check_commands_agents(skills):
    for f in sorted(ROOT.glob("scm-*/commands/*.md")):
        text = f.read_text(encoding="utf-8")
        fm = frontmatter(text)
        if not fm or not fm.get("description"):
            err(f"{f.relative_to(ROOT)}: missing description frontmatter")
        for s in re.findall(r"Skill: `([a-z0-9-]+)`", text):
            if s not in skills:
                err(f"{f.relative_to(ROOT)}: unknown skill {s}")
        if "PENDING HUMAN APPROVAL" not in text:
            err(f"{f.relative_to(ROOT)}: no approval gate statement")
    for f in sorted(ROOT.glob("scm-*/agents/*.md")):
        text = f.read_text(encoding="utf-8")
        fm = frontmatter(text)
        if not fm or fm.get("name") != f.stem or not fm.get("description"):
            err(f"{f.relative_to(ROOT)}: agent frontmatter needs name = file name and description")
        for s in re.findall(r"^- `([a-z0-9-]+)`$", text, re.M):
            if s not in skills:
                err(f"{f.relative_to(ROOT)}: unknown skill {s}")


def check_text_files():
    skip = {"validate_plugins.py"}
    for f in ROOT.rglob("*"):
        if not f.is_file() or f.suffix not in TEXT_EXT or ".git" in f.parts or "dist" in f.parts or f.name in skip:
            continue
        text = f.read_text(encoding="utf-8", errors="ignore")
        if "—" in text or "–" in text:
            err(f"{f.relative_to(ROOT)}: contains an em dash or en dash")
        m = PRIVATE_ID.search(text)
        if m:
            err(f"{f.relative_to(ROOT)}: contains private source ID {m.group(0)}")


def main():
    check_marketplaces()
    skills = check_skills()
    check_commands_agents(skills)
    check_text_files()
    for w in WARN:
        print("warn:", w)
    if ERRORS:
        for e in ERRORS:
            print("error:", e)
        print(f"{len(ERRORS)} error(s)")
        sys.exit(1)
    print(f"ok: {len(plugins())} plugins, {len(skills)} skills, {len(list(ROOT.glob('scm-*/commands/*.md')))} commands, "
          f"{len(list(ROOT.glob('scm-*/agents/*.md')))} agents")


if __name__ == "__main__":
    main()
