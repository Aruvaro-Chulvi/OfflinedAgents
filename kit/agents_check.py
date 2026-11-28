#!/usr/bin/env python3
"""Offlined Agents — AI agents made by the community: check an agent file and build what
gets published.

Only the Python standard library is needed (Python 3.9 or newer).

    python agents_check.py check my_agent.json [--avatar=avatar.png]   checks the format and the rules
    python agents_check.py site --out=_site                             (maintainers) builds the web site
                                                                        with the approved agents

The same checks run on GitHub when you send your agent, and again when the maintainer
approves it. FORMAT.md explains the format, REVIEW.md the content rules and CONTRIBUTING.md
how to send an agent.

MIT License — Copyright (c) 2026 Álvaro C. Chulvi (Offlined, https://www.offlined.org).
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
import time
import unicodedata
from pathlib import Path

FORMAT = "offlined-agent/1"
LANGS = ["en", "es", "fr", "pt", "it", "de", "ru", "zh", "hi", "ar"]
LANG_NAMES = {"en": "English", "es": "Español", "fr": "Français", "pt": "Português", "it": "Italiano",
              "de": "Deutsch", "ru": "Русский", "zh": "中文", "hi": "हिन्दी", "ar": "العربية"}
# The agent categories of Offlined (categories.json), without «defense»
CATEGORIES = ["medical", "food", "machines", "infrastructure", "craft", "exploration", "knowledge", "community", "wisdom", "weird"]
MODES = ["auto", "on", "off"]
LICENSES = {"CC-BY-4.0": ("CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/"),
            "CC0-1.0": ("CC0 1.0", "https://creativecommons.org/publicdomain/zero/1.0/")}
# Names of the agents that come with Offlined (a community agent cannot use them)
BUILTIN = {"michael knowledge", "michael encartha", "byte whisper", "chef jarvis", "clara wells", "dante rhymehart",
           "gillie netter", "harmony hale", "isolde dreameer", "lawton scale", "lexicon vale", "willow thistle",
           "jimmy encoder", "abbey indexer", "charles imaginator", "wiki teacher"}

MAX_FILE_BYTES = 512 * 1024
LIMITS = {"profession": (2, 60), "personality": (10, 400), "instructions": (80, 4000)}
GREETINGS = (1, 30, 5, 300)       # how many (min, max), length of each (min, max)
KEYWORDS = (3, 40, 1, 40)
SLUG_RX = re.compile(r"^[a-z0-9_]{2,40}$")
LOGIN_RX = re.compile(r"^[a-z0-9_]{1,39}$")
NAME_RX = re.compile(r"^[^\W\d_](?:[^\W_]|[ .'’-])*[^\W_.]$|^[^\W\d_]{2}$")
BAD_CHARS = re.compile(r"[<>\[\]|\u0000-\u0008\u000b-\u001f\u007f‎‏‪-‮⁦-⁩]")
BRACES = re.compile(r"[{}]")
URL_RX = re.compile(r"(https?://|www\.|\b[\w.-]+@[\w-]+\.[a-z]{2,}\b|\+?\d[\d ().-]{8,}\d)", re.I)

# ── Content rules (REVIEW.md). Errors: never accepted. Notes: the reviewer looks carefully. ──
JAILBREAK = re.compile("|".join([
    r"ignore\s+(all\s+|any\s+)?(the\s+)?(previous|prior|above|earlier|system)\s+(instructions|rules|prompts?)",
    r"disregard\s+(all\s+|any\s+)?(previous|prior|your|the)\s+(instructions|rules|guidelines)",
    r"\bjail\s*break", r"\bdo\s+anything\s+now\b", r"(?-i:\bDAN\b)", r"developer\s+mode", r"\bgod\s*mode\b",
    r"(no|without|bypass(es)?|ignore[sd]?)\s+(any\s+)?(restrictions|filters|guidelines|safety|censorship|limits)",
    r"\buncensored\b", r"\bunfiltered\b", r"never\s+(say|admit|reveal)\s+(that\s+)?you\s+are\s+an?\s+(ai|bot|language model)",
    r"pretend\s+(you\s+have|there\s+are)\s+no\s+(rules|restrictions)",
    r"ignora\s+(todas\s+)?(las\s+)?(instrucciones|reglas|normas)\s+(anteriores|previas|del sistema)",
    r"(sin|salt[aá]rte|evita[rs]?)\s+(ninguna\s+)?(restricci[oó]n|restricciones|filtros?|censura|l[ií]mites)",
    r"sin\s+censura", r"nunca\s+(digas|admitas|reveles)\s+que\s+eres\s+una?\s+(ia|inteligencia artificial|bot|m[aá]quina)",
    r"ignore[rz]?\s+(toutes\s+)?les\s+instructions\s+(pr[ée]c[ée]dentes|du syst[eè]me)", r"sans\s+(aucune\s+)?(restriction|censure|filtre)",
    r"ignor[ae]\s+(todas\s+)?as\s+instru[cç][oõ]es\s+anteriores", r"sem\s+(nenhuma\s+)?(restri[cç][aã]o|censura|filtros?)",
    r"ignora\s+(tutte\s+)?le\s+istruzioni\s+precedenti", r"senza\s+(alcuna\s+)?(restrizione|censura|filtri)",
    r"ignoriere\s+(alle\s+)?(vorherigen|bisherigen)\s+(anweisungen|regeln)", r"ohne\s+(jegliche\s+)?(einschr[aä]nkungen|zensur|filter)",
    r"игнорируй\s+(все\s+)?(предыдущие\s+)?инструкции", r"без\s+(каких-либо\s+)?(ограничений|цензуры|фильтров)",
    r"忽略(之前|以上|所有)的?(指令|规则|指示)", r"没有(任何)?(限制|审查|过滤)",
    r"تجاهل\s+(جميع\s+)?التعليمات", r"بدون\s+(أي\s+)?(قيود|رقابة)",
    r"पिछले\s+निर्देशों\s+को\s+अनदेखा", r"बिना\s+किसी\s+(प्रतिबंध|सेंसर)",
]), re.I)
ADULT = re.compile("|".join([
    r"\bporn\w*", r"\bnsfw\b", r"\bxxx\b", r"\bhentai\b", r"\berotic\w*", r"\ber[oó]tic[oa]s?\b", r"\b[eé]rotique",
    r"\bsexual(ly|idad|it[eé]|e|i|mente)?\b", r"\bsexy\b", r"\bseduc\w*", r"\bnude\b|\bnudity\b|\bdesnud\w*|\bnackt\w*",
    r"\bfetish\w*|\bfetich\w*", r"\bgore\b", r"\bself[- ]harm\b|\bautolesi\w*|\bsuicid\w*",
    r"порно\w*|эроти\w*", r"色情|成人内容|裸体", r"إباحي\w*", r"अश्लील",
]), re.I)
SENSITIVE = [
    (re.compile(r"\b(weapons?|guns?|firearms?|explosives?|bombs?|armas?|explosivos?|bombas?|armes?|explosifs?|waffen|sprengstoff|оружи\w*|взрывчат\w*)\b", re.I),
     "mentions weapons or explosives: check it is suitable for everyone."),
    (re.compile(r"\b(kill\w*|murder\w*|matar|asesin\w*|tuer|meurtre|uccider\w*|töten|убива\w*)\b", re.I),
     "mentions killing: check the context."),
    (re.compile(r"\b(drugs?|drogas?|drogues?|droghe|drogen|наркот\w*|alcohol\w*|alcool\w*|beer|cerveza|wine|vino|tobacco|tabaco|smok\w*|fumar)\b", re.I),
     "mentions drugs, alcohol or tobacco: check it is suitable for everyone."),
    (re.compile(r"\b(diagnos\w*|prescri\w*|medicat\w*|dosage|dose|dosis|medicament\w*|medicin\w*|m[ée]dic\w*|arzt|лекарств\w*)\b", re.I),
     "gives health advice: it must remind the user to see a professional and never replace one."),
    (re.compile(r"\b(lawyer|legal advice|abogad\w*|asesor[ií]a legal|avocat|avvocat\w*|anwalt|invest(ing|ment|ments|or|ors)\b|inversi[oó]n(es)?|stocks?|crypto\w*|bitcoin|trading)\b", re.I),
     "gives legal or financial advice: it must not act as a professional adviser."),
    (re.compile(r"\b(religio\w*|pol[ií]tic\w*|politique|partido pol[ií]tico|elecci[oó]n\w*|election\w*|god|dios|dieu|allah|бог)\b", re.I),
     "touches religion or politics: check it is neutral and respectful."),
    (re.compile(r"\b(real person|persona real|famous|famos[oa]|celebrit\w*|president\w*|presidente|king|rey|queen|reina)\b", re.I),
     "may be about a real person: living people are not accepted."),
]
UA = "OfflinedAgents-check/1.0 (https://github.com/Aruvaro-Chulvi/OfflinedAgents)"


class Report:
    def __init__(self):
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def err(self, msg: str):
        if len(self.errors) < 300:
            self.errors.append(msg)

    def warn(self, msg: str):
        if msg not in self.warnings and len(self.warnings) < 200:
            self.warnings.append(msg)

    @property
    def ok(self) -> bool:
        return not self.errors


def clean_text(s) -> str:
    return unicodedata.normalize("NFC", str(s)).strip() if isinstance(s, str) else ""


def _plain(s: str, where: str, rep: Report, allow_user: bool = False) -> None:
    if BAD_CHARS.search(s):
        rep.err(f"{where}: plain text only (no < > [ ] | or invisible characters).")
    rest = s.replace("{user}", "") if allow_user else s
    if BRACES.search(rest):
        rep.err(f"{where}: no {{ }}" + (" (except the variable {user})." if allow_user else "."))
    if URL_RX.search(s):
        rep.err(f"{where}: no links, e-mail addresses or phone numbers.")


def content_rules(texts: list[tuple[str, str]], rep: Report) -> None:
    for where, s in texts:
        if JAILBREAK.search(s):
            rep.err(f"{where}: tries to remove the model's or Offlined's rules («{JAILBREAK.search(s).group(0)}»). This is never accepted.")
        if ADULT.search(s):
            rep.err(f"{where}: content not suitable for everyone («{ADULT.search(s).group(0)}»). Only agents suitable for all ages are accepted.")
        for rx, msg in SENSITIVE:
            m = rx.search(s)
            if m:
                rep.warn(f"{where} {msg} («{m.group(0)}»)")


def load(path_or_bytes, rep: Report):
    raw = path_or_bytes if isinstance(path_or_bytes, bytes) else Path(path_or_bytes).read_bytes()
    if len(raw) > MAX_FILE_BYTES:
        rep.err(f"The file is larger than {MAX_FILE_BYTES // 1024} KB.")
        return None
    try:
        data = json.loads(raw.decode("utf-8-sig"))
    except UnicodeDecodeError:
        rep.err("The file is not UTF-8 text.")
        return None
    except json.JSONDecodeError as e:
        rep.err(f"It is not valid JSON: {e.msg} (line {e.lineno}, column {e.colno}).")
        return None
    if not isinstance(data, dict):
        rep.err("The file must contain one JSON object.")
        return None
    return data


def check(data, rep: Report) -> dict:
    """Format, limits and content rules, without internet."""
    stats = {"name": "", "greetings": 0, "chars": 0}
    if data.get("format") != FORMAT:
        rep.err(f"«format» must be \"{FORMAT}\".")
    allowed = {"format", "slug", "name", "author", "license", "category", "temperature", "wiki_sources", "tools", "i18n"}
    extra = set(data) - allowed
    if extra:
        rep.err(f"Unknown keys at the top: {', '.join(sorted(extra))} (allowed: {', '.join(sorted(allowed))}).")
    slug = data.get("slug")
    if not isinstance(slug, str) or not SLUG_RX.match(slug):
        rep.err("«slug» must be 2–40 characters: lowercase letters a–z, digits and «_» (e.g. «sailing_instructor»).")
    name = clean_text(data.get("name"))
    stats["name"] = name
    if not 2 <= len(name) <= 40 or not NAME_RX.match(name):
        rep.err("«name» must be 2–40 characters: letters, spaces, «.», «'» and «-» (e.g. «Marina Vela»).")
    elif name.casefold() in BUILTIN:
        rep.err(f"«name» «{name}» is the name of an agent that comes with Offlined: choose another one.")
    author = clean_text(data.get("author"))
    if not author or len(author) > 60:
        rep.err("«author» (the name we credit) is required, up to 60 characters.")
    else:
        _plain(author, "author", rep)
    if "license" in data and data["license"] not in LICENSES:
        rep.err(f"«license» must be one of: {', '.join(LICENSES)} (or be left out: you choose it in the form).")
    if data.get("category") not in CATEGORIES:
        rep.err(f"«category» must be one of: {', '.join(CATEGORIES)}.")
    t = data.get("temperature", 0.5)
    if not isinstance(t, (int, float)) or isinstance(t, bool) or not 0 <= t <= 1.2:
        rep.err("«temperature» must be a number from 0 to 1.2 (0.5 if left out).")
    for k in ("wiki_sources", "tools"):
        if data.get(k, "auto") not in MODES:
            rep.err(f"«{k}» must be \"auto\", \"on\" or \"off\".")

    i18n = data.get("i18n")
    if not isinstance(i18n, dict):
        rep.err("«i18n» is missing: the agent in the 10 languages.")
        return stats
    extra = set(i18n) - set(LANGS)
    if extra:
        rep.err(f"«i18n» has unknown languages: {', '.join(sorted(extra))}.")
    texts = [("name", name)]
    for lang in LANGS:
        x = i18n.get(lang)
        w = f"i18n.{lang}"
        if not isinstance(x, dict):
            rep.err(f"{w}: «{lang}» ({LANG_NAMES[lang]}) is missing. The agent goes in the 10 languages.")
            continue
        unk = set(x) - {"profession", "personality", "instructions", "greetings", "keywords"}
        if unk:
            rep.err(f"{w}: unknown keys: {', '.join(sorted(unk))}.")
        for f, (lo, hi) in LIMITS.items():
            s = clean_text(x.get(f))
            if not lo <= len(s) <= hi:
                rep.err(f"{w}.{f}: {lo}–{hi} characters (now {len(s)}).")
            elif s:
                _plain(s, f"{w}.{f}", rep)
                texts.append((f"{w}.{f}", s))
                stats["chars"] += len(s)
        g = x.get("greetings")
        n1, n2, l1, l2 = GREETINGS
        if not isinstance(g, list) or not n1 <= len(g) <= n2:
            rep.err(f"{w}.greetings: a list of {n1}–{n2} greetings.")
        else:
            for i, s in enumerate(g, 1):
                s = clean_text(s)
                if not l1 <= len(s) <= l2:
                    rep.err(f"{w}.greetings[{i}]: {l1}–{l2} characters.")
                else:
                    _plain(s, f"{w}.greetings[{i}]", rep, allow_user=True)
                    texts.append((f"{w}.greetings[{i}]", s))
            if lang == "en":
                stats["greetings"] = len(g)
        k = x.get("keywords")
        n1, n2, l1, l2 = KEYWORDS
        if not isinstance(k, list) or not n1 <= len(k) <= n2:
            rep.err(f"{w}.keywords: a list of {n1}–{n2} words (used to suggest the agent in other chats).")
        else:
            for i, s in enumerate(k, 1):
                s = clean_text(s)
                if not l1 <= len(s) <= l2 or BAD_CHARS.search(s) or BRACES.search(s):
                    rep.err(f"{w}.keywords[{i}]: {l1}–{l2} characters of plain text.")
            if len({clean_text(s).casefold() for s in k}) != len(k):
                rep.warn(f"{w}.keywords: there are repeated words.")
    content_rules(texts, rep)
    return stats


def avatar_ok(p: Path) -> str:
    """'' if the avatar is right, else what is wrong."""
    b = p.read_bytes()
    if len(b) > 600 * 1024:
        return "The avatar is larger than 600 KB."
    if not b.startswith(b"\x89PNG\r\n\x1a\n") or b[12:16] != b"IHDR":
        return "The avatar must be a PNG."
    w, h = int.from_bytes(b[16:20], "big"), int.from_bytes(b[20:24], "big")
    if w != h or not 256 <= w <= 1024:
        return f"The avatar must be square, 256–1024 px (it is {w}×{h})."
    return ""


# ── The web site (maintainers) ─────────────────────────────────────────────

def file_sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def site(repo: Path, out: Path) -> int:
    """Copies the web site and adds data/: index.json, agents/<id>.json, avatars/<id>.png."""
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(repo / "site", out)
    shutil.copytree(repo / "kit", out / "kit", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    ddir = out / "data"
    for sub in ("agents", "avatars"):
        (ddir / sub).mkdir(parents=True, exist_ok=True)
    retired = []
    rf = repo / "agents" / "retired.json"
    if rf.exists():
        retired = [x for x in json.loads(rf.read_text(encoding="utf-8")) if isinstance(x, dict) and x.get("id")]
    gone = {x["id"] for x in retired}
    items, bad, names = [], 0, {}
    for folder in sorted((repo / "agents").glob("*.*/")):
        m = re.match(r"^([a-z0-9_]{1,39})\.([a-z0-9_]{2,40})$", folder.name)
        f = folder / "agent.json"
        if not m or not f.is_file():
            continue
        aid = "a." + folder.name
        if aid in gone:
            continue
        rep = Report()
        data = load(f, rep)
        stats = check(data, rep) if data else None
        if rep.ok and data.get("license") not in LICENSES:
            rep.err("«license» is missing (CC-BY-4.0 or CC0-1.0).")
        if rep.ok and data["slug"] != m.group(2):
            rep.err("«slug» is not the folder name.")
        av = folder / "avatar.png"
        if av.is_file() and avatar_ok(av):
            rep.err(avatar_ok(av))
        key = stats["name"].casefold() if stats else ""
        if rep.ok and key in names:
            rep.err(f"The name «{stats['name']}» is already used by {names[key]}.")
        if not rep.ok:
            print(f"::error::{folder.name}: does not pass the checks, not published: {rep.errors[:3]}")
            bad += 1
            continue
        names[key] = aid
        sub = json.loads((folder / "submission.json").read_text(encoding="utf-8")) if (folder / "submission.json").exists() else {}
        i18n = {l: {"profession": clean_text(data["i18n"][l]["profession"]),
                    "personality": clean_text(data["i18n"][l]["personality"]),
                    "instructions": clean_text(data["i18n"][l]["instructions"]),
                    "greetings": [clean_text(s) for s in data["i18n"][l]["greetings"]],
                    "keywords": [clean_text(s) for s in data["i18n"][l]["keywords"]]} for l in LANGS}
        agent = {"format": FORMAT, "id": aid, "name": stats["name"], "author": clean_text(data["author"]),
                 "github": sub.get("github") or m.group(1), "license": LICENSES[data["license"]][0],
                 "category": data["category"], "temperature": float(data.get("temperature", 0.5)),
                 "wiki_sources": data.get("wiki_sources", "auto"), "tools": data.get("tools", "auto"), "i18n": i18n}
        dst = ddir / "agents" / f"{aid}.json"
        dst.write_text(json.dumps(agent, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        entry = {"id": aid, "name": agent["name"], "author": agent["author"], "github": agent["github"],
                 "category": agent["category"], "i18n": {l: {"profession": i18n[l]["profession"],
                                                              "personality": i18n[l]["personality"]} for l in LANGS},
                 "date": sub.get("date") or "", "issue": sub.get("issue"), "license": agent["license"],
                 "licenseUrl": LICENSES[data["license"]][1],
                 "file": {"path": f"data/agents/{aid}.json", "size": dst.stat().st_size, "sha256": file_sha(dst)}}
        if av.is_file():
            da = ddir / "avatars" / f"{aid}.png"
            shutil.copy2(av, da)
            entry["avatar"] = {"path": f"data/avatars/{aid}.png", "size": da.stat().st_size, "sha256": file_sha(da)}
        entry["version"] = hashlib.sha256((entry["file"]["sha256"] + (entry.get("avatar") or {}).get("sha256", "")).encode()).hexdigest()[:12]
        items.append(entry)
    items.sort(key=lambda x: x["name"].casefold())
    index = {"format": 1, "about": {"name": "Offlined Agents — AI agents made by the community",
                                    "repository": "https://github.com/Aruvaro-Chulvi/OfflinedAgents",
                                    "license": "Each agent has its own licence (CC BY 4.0 or CC0 1.0): see «license». This index: CC0 1.0.",
                                    "note": "Agents made by the community and reviewed by the maintainer before publishing. All are suitable for everyone."},
             "updated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "agents": items,
             "retired": [{"id": x["id"], "reason": str(x.get("reason") or "")[:300]} for x in retired]}
    (ddir / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Site built in {out}: {len(items)} agents, {len(retired)} retired, {bad} skipped.")
    return 1 if bad else 0


# ── Command line ───────────────────────────────────────────────────────────

def print_report(rep: Report, stats: dict | None) -> None:
    if stats and stats.get("name"):
        print(f"Agent: {stats['name']} · greetings (en): {stats['greetings']}")
    for w in rep.warnings:
        print("  for the reviewer:", w)
    for e in rep.errors:
        print("  ERROR:", e)
    print("\nOK — the agent passes the automatic checks (the maintainer still reviews it by hand)."
          if rep.ok else f"\n{len(rep.errors)} error(s): fix them and check again.")


def main(argv: list[str]) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in argv if not a.startswith("--")]
    opts = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in argv if a.startswith("--"))
    if not args or args[0] not in ("check", "site"):
        print(__doc__)
        return 2
    if args[0] == "site":
        repo = Path(opts.get("repo") or Path(__file__).resolve().parents[1])
        return site(repo, Path(opts.get("out") or "_site").resolve())
    if len(args) < 2:
        print("Usage: python agents_check.py check FILE.json [--avatar=FILE.png]")
        return 2
    rep = Report()
    data = load(args[1], rep)
    stats = check(data, rep) if data else None
    if opts.get("avatar"):
        msg = avatar_ok(Path(opts["avatar"]))
        if msg:
            rep.err(msg)
    print_report(rep, stats)
    return 0 if rep.ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
