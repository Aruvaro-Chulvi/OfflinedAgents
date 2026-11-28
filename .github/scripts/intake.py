"""Offlined Agents — agents sent with the «New AI agent» issue form.

Run by .github/workflows/intake.yml when such an issue is opened or edited. It reads the
issue (from environment variables, never from the command line), downloads the attached
agent (and avatar), checks it with kit/agents_check.py, writes a report and, if everything
is right, puts the agent in agents/<user>.<slug>/ so the workflow can open a pull request.

    python .github/scripts/intake.py --out=work

Environment: ISSUE_BODY, ISSUE_NUMBER, ISSUE_USER, ISSUE_CREATED.
Writes work/report.md (the comment for the issue) and work/result.json.
Nothing in the issue is ever executed: the agent is JSON and the avatar is checked as PNG.
"""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kit"))
import agents_check as ac  # noqa: E402

MARK = "<!-- offlined-agents-bot -->"
FORM_LICENSES = {"cc by 4.0": "CC-BY-4.0", "cc0 1.0": "CC0-1.0"}
ATTACH_RX = re.compile(r"https://github\.com/(?:user-attachments/(?:files|assets)/[\w./%-]+|[\w.-]+/[\w.-]+/files/\d+/[\w.%-]+)")
UA = {"User-Agent": "OfflinedAgents-intake"}
REVIEW_NOTE = ("**Passing the checks does not mean the agent is approved.** It now waits for the maintainer's review "
               "(the content rules are in [REVIEW.md](https://github.com/Aruvaro-Chulvi/OfflinedAgents/blob/main/REVIEW.md)): "
               "it may take a while, you may be asked for changes here, and it may not be accepted. It only appears in "
               "Offlined if the pull request is merged.\n\n"
               "**Pasar las comprobaciones no significa que el agente esté aprobado.** Ahora queda pendiente de la revisión "
               "del responsable (las normas de contenido están en [REVIEW.md](https://github.com/Aruvaro-Chulvi/OfflinedAgents/blob/main/REVIEW.md)): "
               "puede tardar, te pueden pedir cambios aquí y puede no aceptarse. Solo aparece en Offlined si se acepta el pull request.\n")


def sections(body: str) -> dict:
    out, cur = {}, None
    for line in body.replace("\r\n", "\n").split("\n"):
        if line.startswith("### "):
            cur = line[4:].strip()
            out[cur] = ""
        elif cur is not None:
            out[cur] += line + "\n"
    return {k: v.strip() for k, v in out.items()}


def find(sec: dict, start: str) -> str:
    return next((v for k, v in sec.items() if k.lower().startswith(start)), "")


def fetch(url: str, limit: int) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        data = r.read(limit + 1)
    if len(data) > limit:
        raise ValueError("too_big")
    return data


def main() -> int:
    opts = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    out = Path(opts.get("out") or "work")
    out.mkdir(parents=True, exist_ok=True)
    body = os.environ.get("ISSUE_BODY", "")
    issue = int(os.environ.get("ISSUE_NUMBER") or 0)
    user = os.environ.get("ISSUE_USER", "")
    login = user.lower().replace("-", "_")
    created = (os.environ.get("ISSUE_CREATED") or "")[:10]
    sec = sections(body)
    rep = ac.Report()
    result = {"ok": False, "folder": "", "id": "", "title": "", "slug": ""}
    stats = None

    if not ac.LOGIN_RX.match(login):
        rep.err("Unexpected GitHub user name.")
    if len(re.findall(r"^- \[[xX]\] ", find(sec, "confirmation"), re.M)) < 4:
        rep.err("Tick the four boxes of «Confirmation». · Marca las cuatro casillas de «Confirmación».")
    lic_text = find(sec, "licence").lower()
    license_id = next((v for k, v in FORM_LICENSES.items() if lic_text.startswith(k)), "")
    if not license_id:
        rep.err("Choose a licence: CC BY 4.0 or CC0 1.0. · Elige una licencia: CC BY 4.0 o CC0 1.0.")
    files = [u for u in ATTACH_RX.findall(find(sec, "agent file")) if not u.lower().endswith((".png", ".jpg", ".jpeg", ".gif"))]
    data = None
    if len(files) != 1:
        rep.err("Attach exactly one .json file in «Agent file». · Adjunta exactamente un archivo .json en «Archivo del agente».")
    else:
        try:
            data = ac.load(fetch(files[0], ac.MAX_FILE_BYTES), rep)
        except ValueError:
            rep.err(f"The file is larger than {ac.MAX_FILE_BYTES // 1024} KB.")
        except Exception as e:
            rep.err(f"Could not download the attached file ({e}).")
    if data:
        stats = ac.check(data, rep)
        folder_name = f"{login}.{data.get('slug')}"
        for other in (ROOT / "agents").glob("*.*/"):
            try:
                o = json.loads((other / "agent.json").read_text(encoding="utf-8"))
            except Exception:
                continue
            if other.name != folder_name and stats["name"] and ac.clean_text(o.get("name")).casefold() == stats["name"].casefold():
                rep.err(f"The name «{stats['name']}» is already used by another agent: choose another one. · Ese nombre ya lo usa otro agente.")

    avatar = None
    aurls = ATTACH_RX.findall(find(sec, "avatar"))
    if len(aurls) > 1:
        rep.err("Attach at most one avatar. · Adjunta como mucho un avatar.")
    elif aurls:
        try:
            avatar = fetch(aurls[0], 600 * 1024)
        except ValueError:
            rep.err("The avatar is larger than 600 KB. · El avatar pasa de 600 KB.")
        except Exception as e:
            rep.err(f"Could not download the avatar ({e}).")
        if avatar is not None:
            tmp = out / "avatar.png"
            tmp.write_bytes(avatar)
            msg = ac.avatar_ok(tmp)
            if msg:
                rep.err(msg + " · El avatar debe ser un PNG cuadrado de 256–1024 px, hasta 600 KB.")
                avatar = None

    if data and isinstance(data.get("slug"), str) and ac.SLUG_RX.match(data["slug"]):
        slug = data["slug"]
        result.update(slug=slug, folder=f"{login}.{slug}", id=f"a.{login}.{slug}", title=stats["name"] if stats else "")

    if rep.ok and data:
        data["license"] = license_id
        folder = ROOT / "agents" / result["folder"]
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "agent.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        if avatar is not None:
            (folder / "avatar.png").write_bytes(avatar)
        elif (folder / "avatar.png").exists() and not aurls:
            (folder / "avatar.png").unlink()
        sub = {"github": user, "issue": issue, "date": created, "license": license_id,
               "note": "Sent with the «New AI agent» form; the author chose the licence and ticked the confirmation boxes."}
        (folder / "submission.json").write_text(json.dumps(sub, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        result["ok"] = True

    L = [MARK]
    if result["ok"]:
        L.append("## ✅ Your agent passes the automatic checks · Tu agente pasa las comprobaciones automáticas\n")
        L.append(REVIEW_NOTE)
        L.append("A pull request with it has been opened for the review. Thank you!\n\nSe ha abierto un pull request con él para la revisión. ¡Gracias!\n")
    else:
        L.append("## ❌ Your agent needs some changes · Tu agente necesita algunos cambios\n")
        L.append("Fix the file, then **edit this issue** and replace the attachment: it is checked again.\n\n"
                 "Corrige el archivo y después **edita este issue** cambiando el adjunto: se vuelve a comprobar.\n")
    if result["id"]:
        L.append(f"- **Id:** `{result['id']}`" + (f" — {result['title']}" if result["title"] else ""))
    if license_id:
        L.append(f"- **Licence · Licencia:** {ac.LICENSES[license_id][0]}")
    L.append(f"- **Avatar:** {'yes · sí' if avatar is not None else 'no (Offlined shows a default one · Offlined pone uno genérico)'}\n")
    if rep.errors:
        L.append(f"### Errors · Errores ({len(rep.errors)})\n")
        L += [f"- {e}" for e in rep.errors[:150]]
        L.append("")
    if rep.warnings:
        L.append(f"<details><summary>For the reviewer · Para la revisión ({len(rep.warnings)})</summary>\n")
        L += [f"- {w}" for w in rep.warnings[:150]]
        L.append("\n</details>\n")
    L.append("<sub>[Format](https://github.com/Aruvaro-Chulvi/OfflinedAgents/blob/main/kit/FORMAT.md) · "
             "[Rules · Normas](https://github.com/Aruvaro-Chulvi/OfflinedAgents/blob/main/REVIEW.md) · "
             "[Web checker · Comprobador web](https://aruvaro-chulvi.github.io/OfflinedAgents/kit/check.html)</sub>")
    (out / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (out / "result.json").write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        print(f"::error::{e}")
        raise
