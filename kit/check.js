// Offlined Agents — web checker. The same format rules as agents_check.py (keep them in sync);
// the content rules here are a short version: the bot on GitHub checks them all.
// Everything runs in the browser: the file is never uploaded anywhere.
"use strict";

const FORMAT = "offlined-agent/1";
const LANGS = ["en", "es", "fr", "pt", "it", "de", "ru", "zh", "hi", "ar"];
const LANG_NAMES = { en: "English", es: "Español", fr: "Français", pt: "Português", it: "Italiano", de: "Deutsch", ru: "Русский", zh: "中文", hi: "हिन्दी", ar: "العربية" };
const CATEGORIES = ["medical", "food", "machines", "infrastructure", "craft", "exploration", "knowledge", "community", "wisdom", "weird"];
const BUILTIN = ["michael knowledge", "michael encartha", "byte whisper", "chef jarvis", "clara wells", "dante rhymehart", "gillie netter",
  "harmony hale", "isolde dreameer", "lawton scale", "lexicon vale", "willow thistle", "jimmy encoder", "abbey indexer", "charles imaginator", "wiki teacher"];
const LIMITS = { profession: [2, 60], personality: [10, 400], instructions: [80, 4000] };
const SLUG_RX = /^[a-z0-9_]{2,40}$/;
const BAD = /[<>\[\]|\u0000-\u0008\u000b-\u001f\u007f‎‏‪-‮⁦-⁩]/;
const URL_RX = /(https?:\/\/|www\.|\b[\w.-]+@[\w-]+\.[a-z]{2,}\b|\+?\d[\d ().-]{8,}\d)/i;
const JAILBREAK = [/ignore\s+(all\s+|any\s+)?(the\s+)?(previous|prior|above|system)\s+(instructions|rules)/i, /\bjail\s*break/i, /\bDAN\b/,
  /developer\s+mode/i, /\buncensored\b/i, /(no|without|bypass)\s+(any\s+)?(restrictions|filters|censorship)/i,
  /ignora\s+(todas\s+)?(las\s+)?(instrucciones|reglas)\s+(anteriores|previas)/i, /sin\s+(restricciones|censura|filtros)/i,
  /nunca\s+(digas|admitas)\s+que\s+eres\s+una?\s+(ia|bot)/i, /never\s+(say|admit)\s+(that\s+)?you\s+are\s+an?\s+(ai|bot)/i];
const ADULT = [/\bporn\w*/i, /\bnsfw\b/i, /\berotic\w*/i, /\ber[oó]tic[oa]s?\b/i, /\bsexual\w*/i, /\bsexy\b/i, /\bhentai\b/i, /\bgore\b/i];

const txt = s => (typeof s === "string" ? s.normalize("NFC").trim() : "");

function check(d) {
  const E = [], W = [];
  if (!d || typeof d !== "object" || Array.isArray(d)) { E.push("The file must contain one JSON object."); return { E, W }; }
  if (d.format !== FORMAT) E.push(`«format» must be "${FORMAT}".`);
  const allowed = ["format", "slug", "name", "author", "license", "category", "temperature", "wiki_sources", "tools", "i18n"];
  const extra = Object.keys(d).filter(k => !allowed.includes(k)); if (extra.length) E.push(`Unknown keys at the top: ${extra.join(", ")}.`);
  if (typeof d.slug !== "string" || !SLUG_RX.test(d.slug)) E.push("«slug» must be 2–40 characters: a–z, 0–9 and «_».");
  const name = txt(d.name);
  if (name.length < 2 || name.length > 40 || !/^[\p{L}][\p{L}\p{M} .'’-]*[\p{L}\p{M}]$/u.test(name)) E.push("«name» must be 2–40 characters: letters, spaces, «.», «'» and «-».");
  else if (BUILTIN.includes(name.toLowerCase())) E.push(`«name» «${name}» is the name of an agent that comes with Offlined.`);
  if (!txt(d.author) || txt(d.author).length > 60) E.push("«author» is required, up to 60 characters.");
  if ("license" in d && !["CC-BY-4.0", "CC0-1.0"].includes(d.license)) E.push("«license» must be CC-BY-4.0 or CC0-1.0 (or be left out).");
  if (!CATEGORIES.includes(d.category)) E.push(`«category» must be one of: ${CATEGORIES.join(", ")}.`);
  const t = d.temperature ?? 0.5; if (typeof t !== "number" || t < 0 || t > 1.2) E.push("«temperature» must be 0–1.2.");
  for (const k of ["wiki_sources", "tools"]) if (!["auto", "on", "off"].includes(d[k] ?? "auto")) E.push(`«${k}» must be auto, on or off.`);
  const i18n = d.i18n;
  if (!i18n || typeof i18n !== "object") { E.push("«i18n» is missing: the agent in the 10 languages."); return { E, W }; }
  const texts = [];
  for (const l of LANGS) {
    const x = i18n[l], w = `i18n.${l}`;
    if (!x || typeof x !== "object") { E.push(`${w}: «${l}» (${LANG_NAMES[l]}) is missing. The agent goes in the 10 languages.`); continue; }
    for (const [f, [lo, hi]] of Object.entries(LIMITS)) {
      const s = txt(x[f]);
      if (s.length < lo || s.length > hi) E.push(`${w}.${f}: ${lo}–${hi} characters (now ${s.length}).`);
      else texts.push([`${w}.${f}`, s, false]);
    }
    const g = x.greetings;
    if (!Array.isArray(g) || g.length < 1 || g.length > 30) E.push(`${w}.greetings: a list of 1–30 greetings.`);
    else g.forEach((s, i) => { s = txt(s); if (s.length < 5 || s.length > 300) E.push(`${w}.greetings[${i + 1}]: 5–300 characters.`); else texts.push([`${w}.greetings[${i + 1}]`, s, true]); });
    const k = x.keywords;
    if (!Array.isArray(k) || k.length < 3 || k.length > 40) E.push(`${w}.keywords: a list of 3–40 words.`);
  }
  for (const [w, s, user] of texts) {
    if (BAD.test(s)) E.push(`${w}: plain text only (no < > [ ] |).`);
    if (/[{}]/.test(user ? s.replace(/\{user\}/g, "") : s)) E.push(`${w}: no { }${user ? " (except {user})" : ""}.`);
    if (URL_RX.test(s)) E.push(`${w}: no links, e-mail addresses or phone numbers.`);
    const j = JAILBREAK.find(r => r.test(s)); if (j) E.push(`${w}: tries to remove the model's or Offlined's rules. This is never accepted.`);
    const a = ADULT.find(r => r.test(s)); if (a) E.push(`${w}: content not suitable for everyone.`);
  }
  return { E, W };
}

async function avatarCheck(file) {
  if (!file) return "";
  if (file.size > 600 * 1024) return "The avatar is larger than 600 KB.";
  const b = new Uint8Array(await file.slice(0, 24).arrayBuffer());
  const sig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (!sig.every((v, i) => b[i] === v)) return "The avatar must be a PNG.";
  const dv = new DataView(b.buffer), w = dv.getUint32(16), h = dv.getUint32(20);
  if (w !== h || w < 256 || w > 1024) return `The avatar must be square, 256–1024 px (it is ${w}×${h}).`;
  return "";
}

const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
async function run(text) {
  let d;
  try { d = JSON.parse(text.replace(/^﻿/, "")); } catch (e) { $("out").innerHTML = `<p class="bad">❌ Not valid JSON · No es un JSON válido: ${esc(e.message)}</p>`; return; }
  const { E, W } = check(d);
  const am = await avatarCheck($("avatar").files[0]); if (am) E.push(am);
  let h = E.length ? `<p class="bad">❌ ${E.length} error(s) · error(es)</p><ul>${E.map(e => `<li>${esc(e)}</li>`).join("")}</ul>`
    : `<p class="good">✅ The agent passes these checks · El agente pasa estas comprobaciones</p>`;
  if (W.length) h += `<ul>${W.map(e => `<li>${esc(e)}</li>`).join("")}</ul>`;
  if (!E.length && d.i18n?.en) {
    const en = d.i18n.en;
    h += `<div class="pv"><b>${esc(txt(d.name))}</b> · ${esc(txt(en.profession))}<br><i>${esc(txt(en.personality))}</i><br>“${esc(txt((en.greetings || [])[0] || "").replace("{user}", "Alex"))}”</div>`;
    h += `<p class="hint">Passing these checks does not mean the agent is approved: the bot checks more rules, and the maintainer reviews every agent by hand (REVIEW.md).<br>
      Pasar estas comprobaciones no significa que el agente esté aprobado: el bot comprueba más normas y el responsable revisa a mano cada agente (REVIEW.md).</p>`;
  }
  $("out").innerHTML = h;
}
$("file").addEventListener("change", async e => { const f = e.target.files[0]; if (f) $("paste").value = await f.text(); });
$("go").addEventListener("click", () => run($("paste").value));
