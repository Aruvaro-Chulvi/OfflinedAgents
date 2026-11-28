// Offlined Agents — gallery of the approved agents (data/index.json).
"use strict";
const LANGS = ["en", "es", "fr", "pt", "it", "de", "ru", "zh", "hi", "ar"];
const LANG_NAMES = { en: "English", es: "Español", fr: "Français", pt: "Português", it: "Italiano", de: "Deutsch", ru: "Русский", zh: "中文", hi: "हिन्दी", ar: "العربية" };
const UI = {
  en: { h1: "Community Agents", intro: "AI agents made by the Offlined community, reviewed by hand before publishing and suitable for everyone. Add them inside Offlined: Agents → Community.",
        add: "+ Send your agent", by: "by", none: "No agents yet.", search: "Search", greet: "Greeting", instr: "Instructions", close: "Close",
        foot: "Each agent has its own licence (shown on it).", check: "Agent checker", rules: "Review rules" },
  es: { h1: "Agentes de la comunidad", intro: "Agentes de IA hechos por la comunidad de Offlined, revisados a mano antes de publicarse y aptos para todos. Se añaden dentro de Offlined: Agentes → Comunidad.",
        add: "+ Envía tu agente", by: "por", none: "Todavía no hay agentes.", search: "Buscar", greet: "Saludo", instr: "Instrucciones", close: "Cerrar",
        foot: "Cada agente tiene su propia licencia (aparece en él).", check: "Comprobador de agentes", rules: "Normas de revisión" },
};
let lang = (navigator.language || "en").slice(0, 2); if (!LANGS.includes(lang)) lang = "en";
try { const s = localStorage.getItem("agents_lang"); if (LANGS.includes(s)) lang = s; } catch { }
const T = k => (UI[lang] || UI.en)[k] || UI.en[k];
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const $ = id => document.getElementById(id);
let index = { agents: [] };
const cache = {};
const av = a => a.avatar ? `<div class="av" style="background-image:url('${esc(a.avatar.path)}')"></div>` : `<div class="av">${esc(a.name[0])}</div>`;

function render() {
  document.documentElement.lang = lang; document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
  $("h1").textContent = T("h1"); $("intro").textContent = T("intro"); $("add").textContent = T("add"); $("q").placeholder = T("search");
  $("foot").innerHTML = `${esc(T("foot"))} · <a href="kit/check.html">${esc(T("check"))}</a> · <a href="https://github.com/Aruvaro-Chulvi/OfflinedAgents/blob/main/REVIEW.md">${esc(T("rules"))}</a> · <a href="https://github.com/Aruvaro-Chulvi/OfflinedAgents">GitHub</a>`;
  const q = $("q").value.trim().toLowerCase();
  const list = index.agents.filter(a => !q || (a.name + " " + (a.i18n[lang] || a.i18n.en).profession).toLowerCase().includes(q));
  $("list").innerHTML = list.length ? list.map(a => {
    const i = a.i18n[lang] || a.i18n.en;
    return `<article class="card" data-id="${esc(a.id)}">${av(a)}<div><h3>${esc(a.name)}</h3><div class="pro">${esc(i.profession)}</div><div class="by">${esc(T("by"))} ${esc(a.author)}</div></div></article>`;
  }).join("") : `<p class="empty">${esc(T("none"))}</p>`;
  document.querySelectorAll(".card").forEach(c => c.onclick = () => open(c.dataset.id));
}

async function open(id) {
  const e = index.agents.find(a => a.id === id); if (!e) return;
  const a = cache[id] || (cache[id] = await fetch(e.file.path).then(r => r.json()));
  const i = a.i18n[lang] || a.i18n.en;
  $("dlg").innerHTML = `<div class="head">${av(e)}<div><h2 style="margin:0">${esc(a.name)}</h2><div>${esc(i.profession)}</div>
    <div style="color:var(--muted);font-size:13px">${esc(T("by"))} ${a.github ? `<a href="https://github.com/${esc(a.github)}">${esc(a.author)}</a>` : esc(a.author)} · ${esc(a.license)}</div></div></div>
    <p><i>${esc(i.personality)}</i></p>
    <p><b>${esc(T("greet"))}:</b> “${esc((i.greetings[0] || "").replace(/\{user\}/g, "Alex"))}”</p>
    <details><summary>${esc(T("instr"))}</summary><pre>${esc(i.instructions)}</pre></details>
    <form method="dialog"><button>${esc(T("close"))}</button></form>`;
  $("dlg").showModal();
}

$("lang").innerHTML = LANGS.map(l => `<option value="${l}"${l === lang ? " selected" : ""}>${LANG_NAMES[l]}</option>`).join("");
$("lang").onchange = e => { lang = e.target.value; try { localStorage.setItem("agents_lang", lang); } catch { } render(); };
$("q").oninput = render;
fetch("data/index.json").then(r => r.json()).then(d => { index = d; render(); }).catch(() => render());
