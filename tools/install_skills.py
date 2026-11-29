#!/usr/bin/env python3
"""Install the skills (and optionally commands and agents) into the folders each AI tool reads.

All skills follow the open Agent Skills format (a folder with SKILL.md), so the same folders work in
several tools. This script only copies or links files on your machine; it needs no network and no packages.

Targets and the folders they write (user scope, under your home directory):
  claude   ~/.claude/skills      (+ commands -> ~/.claude/commands, agents -> ~/.claude/agents)
  agents   ~/.agents/skills      shared location read by Codex, Gemini CLI and Cursor
  codex    ~/.codex/skills       older Codex location, also read by Cursor
  gemini   ~/.gemini/skills      (+ commands -> ~/.gemini/commands/*.toml)
  copilot  ~/.copilot/skills     GitHub Copilot CLI and agent mode
  cursor   ~/.cursor/skills
Project scope (--scope project) writes .claude/skills, .agents/skills, .gemini/skills, .github/skills or .cursor/skills
inside --project-dir instead.

Folder conventions change between tool versions. If a tool does not pick the skills up, check its current docs
for the skills folder and use --dest to install there directly.

Examples:
  python tools/install_skills.py --target claude --with-commands --with-agents
  python tools/install_skills.py --target agents
  python tools/install_skills.py --target gemini --with-commands
  python tools/install_skills.py --target copilot --scope project --project-dir ~/work/my-repo
  python tools/install_skills.py --dest ~/somewhere/skills --plugins scm-procurement --link
  python tools/install_skills.py --target all --dry-run
"""
import argparse
import json
import os
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
USER = {"claude": ".claude/skills", "agents": ".agents/skills", "codex": ".codex/skills", "gemini": ".gemini/skills",
        "copilot": ".copilot/skills", "cursor": ".cursor/skills"}
PROJECT = {"claude": ".claude/skills", "agents": ".agents/skills", "codex": ".agents/skills", "gemini": ".gemini/skills",
           "copilot": ".github/skills", "cursor": ".cursor/skills"}


def skills(plugins):
    for p in sorted(ROOT.glob("scm-*/skills/*/SKILL.md")):
        plugin = p.parts[-4]
        if not plugins or plugin in plugins:
            yield plugin, p.parent


def place(src, dst, link, dry):
    if dry:
        print(f"would {'link' if link else 'copy'} {src.relative_to(ROOT)} -> {dst}")
        return
    if dst.is_symlink() or dst.is_file():
        dst.unlink()
    elif dst.exists():
        shutil.rmtree(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    if link:
        os.symlink(src, dst, target_is_directory=src.is_dir())
    elif src.is_dir():
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    else:
        shutil.copy2(src, dst)


def command_to_toml(md_text):
    m = re.match(r"---\n(.*?)\n---\n(.*)", md_text, re.S)
    meta, body = (m.group(1), m.group(2)) if m else ("", md_text)
    desc = ""
    for line in meta.splitlines():
        if line.startswith("description:"):
            desc = json.loads(line.split(":", 1)[1].strip())
    body = body.replace("{{args}}", "{ {args} }") + "\n\nUser input: {{args}}\n"
    return f'description = {json.dumps(desc)}\nprompt = """\n{body.replace(chr(34) * 3, chr(39) * 3)}"""\n'


def install(target, base, link, dry, plugins, with_commands, with_agents, scope):
    n = 0
    for _, sdir in skills(plugins):
        place(sdir, base / sdir.name, link, dry)
        n += 1
    print(f"{target}: {n} skills -> {base}")
    if with_commands and target in ("claude", "gemini") and scope == "user":
        cdir = Path.home() / (".claude/commands" if target == "claude" else ".gemini/commands")
        for c in sorted(ROOT.glob("scm-*/commands/*.md")):
            if plugins and c.parts[-3] not in plugins:
                continue
            if target == "claude":
                place(c, cdir / c.name, link, dry)
            elif dry:
                print(f"would write {cdir / (c.stem + '.toml')}")
            else:
                cdir.mkdir(parents=True, exist_ok=True)
                (cdir / f"{c.stem}.toml").write_text(command_to_toml(c.read_text(encoding="utf-8")), encoding="utf-8")
        print(f"{target}: commands -> {cdir}")
    if with_agents and target == "claude" and scope == "user":
        adir = Path.home() / ".claude/agents"
        for a in sorted(ROOT.glob("scm-*/agents/*.md")):
            if not plugins or a.parts[-3] in plugins:
                place(a, adir / a.name, link, dry)
        print(f"claude: agents -> {adir}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--target", choices=sorted(USER) + ["all"])
    ap.add_argument("--dest", help="install skills into this folder instead of a target's default")
    ap.add_argument("--scope", choices=["user", "project"], default="user")
    ap.add_argument("--project-dir", default=".")
    ap.add_argument("--plugins", default="", help="comma-separated plugin names, default all")
    ap.add_argument("--link", action="store_true", help="symlink instead of copy (updates follow git pull)")
    ap.add_argument("--with-commands", action="store_true")
    ap.add_argument("--with-agents", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    plugins = {p.strip() for p in a.plugins.split(",") if p.strip()}
    if a.dest:
        install("custom", Path(a.dest).expanduser(), a.link, a.dry_run, plugins, False, False, a.scope)
        return
    if not a.target:
        ap.error("use --target or --dest")
    targets = sorted(USER) if a.target == "all" else [a.target]
    for t in targets:
        base = (Path.home() / USER[t]) if a.scope == "user" else (Path(a.project_dir).expanduser() / PROJECT[t])
        install(t, base, a.link, a.dry_run, plugins, a.with_commands, a.with_agents, a.scope)


if __name__ == "__main__":
    main()
