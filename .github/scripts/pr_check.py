"""Offlined Agents — checks a pull request that adds or changes agents.

Run by .github/workflows/check.yml with the tools of the BASE branch (so a pull request
cannot change how it is checked) on the pull request's files:

    python base/.github/scripts/pr_check.py --repo=pr --base=SHA --out=work

Environment: PR_BODY, PR_USER. Writes work/report.md. Exit 1 if there are errors.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TOOLS / "kit"))
import agents_check as ac  # noqa: E402

MAINTAINERS = {"aruvaro-chulvi", "github-actions[bot]"}
ALLOWED = {"agent.json", "avatar.png", "submission.json"}
PATH_RX = re.compile(r"^agents/([a-z0-9_]{1,39})\.([a-z0-9_]{2,40})/([^/]+)$")


def main() -> int:
    opts = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    repo, out = Path(opts["repo"]), Path(opts.get("out") or "work")
    out.mkdir(parents=True, exist_ok=True)
    user = os.environ.get("PR_USER", "")
    body = os.environ.get("PR_BODY", "")
    maint = user.lower() in MAINTAINERS
    login = user.lower().replace("-", "_")
    changed = subprocess.run(["git", "-C", str(repo), "diff", "--name-only", "--no-renames", f"{opts['base']}...HEAD"],
                             check=True, capture_output=True, text=True, encoding="utf-8").stdout.split()
    errors, lines, folders = [], [], set()
    for p in changed:
        if not p.startswith("agents/") or p == "agents/retired.json":
            if not maint:
                errors.append(f"`{p}`: a community pull request can only change files in `agents/<user>.<slug>/`.")
            continue
        m = PATH_RX.match(p)
        if not m or m.group(3) not in ALLOWED:
            errors.append(f"`{p}`: only `agents/<user>.<slug>/agent.json`, `avatar.png` and `submission.json` are allowed.")
            continue
        if not maint and m.group(1) != login:
            errors.append(f"`{p}`: the folder must start with your GitHub user: `agents/{login}.<slug>/`.")
        if m.group(3) == "submission.json" and not maint:
            errors.append(f"`{p}`: this file is written by the maintainer's tools.")
        folders.add((m.group(1), m.group(2)))
    if not maint and len(re.findall(r"^\s*- \[[xX]\] ", body, re.M)) < 4:
        errors.append("Tick the four boxes of «Confirmation» in the pull request description.")
    if not maint and len(folders) > 1:
        errors.append("One agent per pull request, please. · Un agente por pull request, por favor.")

    names = {}
    for other in (repo / "agents").glob("*.*/"):
        try:
            names.setdefault(ac.clean_text(json.loads((other / "agent.json").read_text(encoding="utf-8")).get("name")).casefold(), []).append(other.name)
        except Exception:
            pass
    for user_dir, slug in sorted(folders):
        folder = repo / "agents" / f"{user_dir}.{slug}"
        f = folder / "agent.json"
        lines.append(f"### `a.{user_dir}.{slug}`\n")
        if not f.is_file():
            lines.append("Folder removed or without agent.json (the agent is withdrawn).\n")
            continue
        rep = ac.Report()
        data = ac.load(f, rep)
        stats = ac.check(data, rep) if data else None
        if data and data.get("slug") != slug:
            rep.err(f"«slug» must be «{slug}», like the folder.")
        if data and data.get("license") not in ac.LICENSES:
            rep.err("«license» is required in a pull request: «CC-BY-4.0» or «CC0-1.0».")
        if stats and len(names.get(stats["name"].casefold(), [])) > 1:
            rep.err(f"The name «{stats['name']}» is used by more than one agent.")
        av = folder / "avatar.png"
        if av.exists() and ac.avatar_ok(av):
            rep.err(ac.avatar_ok(av))
        lines += [f"- ❌ {e}" for e in rep.errors[:200]]
        lines += [f"- for the reviewer: {w}" for w in rep.warnings[:100]]
        lines.append("")
        errors += [f"a.{user_dir}.{slug}: {e}" for e in rep.errors]

    head = ["## ✅ Agent checks passed (the maintainer still reviews it by hand)" if not errors else f"## ❌ {len(errors)} problem(s)", ""]
    head += [f"- {e}" for e in errors[:50] if not e.startswith("a.")]
    (out / "report.md").write_text("\n".join(head + [""] + lines) + "\n", encoding="utf-8")
    print("\n".join(head + lines))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
