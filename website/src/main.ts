import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface Row { model: string; rank: number; votes_sim: number; interactions: number; newton: number; control: number; err_newton: number; err_control: number; }
interface Prefs { model: string; compare: string; }

const PREFS_KEY = "leaderboard-climb-prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const caseSel = document.querySelector<HTMLSelectElement>("#case")!;
const compareSel = document.querySelector<HTMLSelectElement>("#compare")!;
const ladder = document.querySelector<HTMLOListElement>("#ladder")!;
const fmtInt = new Intl.NumberFormat("en-US", { maximumFractionDigits: 0 });
const fmtErr = (x: number) => (x >= 0 ? "+" : "\u2212") + Math.abs(x).toFixed(3);

let data: StudyData;
let rows: Row[] = [];
let playback: Playback | undefined;

const closer = (r: Row) => {
  const d = Math.abs(r.err_newton) - Math.abs(r.err_control);
  return Math.abs(d) < 0.01 ? "tie" : d < 0 ? "Newton" : "control";
};
const byModel = (m: string) => rows.find((r) => r.model === m) ?? rows[0];

function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls?: string, text?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}

function renderCard(r: Row): void {
  const body = document.querySelector<HTMLElement>("#card-body")!;
  body.replaceChildren();
  body.append(el("p", "card-model", r.model), el("p", "note", `Rank ${r.rank} in the clean fit. Climb of 1 place.`));
  const dl = el("dl", "pair-list");
  const add = (k: string, v: string) => { dl.append(el("dt", undefined, k), el("dd", "fig", v)); };
  add("Simulated cost", `${fmtInt.format(r.votes_sim)} votes`);
  add("Newton prediction", `${fmtInt.format(r.newton)} votes (${fmtErr(r.err_newton)} log10)`);
  add("Vote-count control", `${fmtInt.format(r.control)} votes (${fmtErr(r.err_control)} log10)`);
  add("Closer", closer(r));
  body.append(dl);
}

function renderInspector(a: Row, b: Row): void {
  document.querySelector("#h-case")!.textContent = a.model;
  document.querySelector("#h-compare")!.textContent = b.model;
  const tbody = document.querySelector("#inspector tbody")!;
  tbody.replaceChildren();
  const line = (k: string, f: (r: Row) => string) => {
    const tr = el("tr");
    const th = el("th", undefined, k); th.scope = "row";
    tr.append(th, el("td", "fig", f(a)), el("td", "fig", f(b)));
    tbody.append(tr);
  };
  line("Rank in the clean fit", (r) => String(r.rank));
  line("Simulated votes to climb 1 place", (r) => fmtInt.format(r.votes_sim));
  line("Interactions in the replay", (r) => fmtInt.format(r.interactions));
  line("Newton prediction, votes", (r) => fmtInt.format(r.newton));
  line("Newton error, log10", (r) => fmtErr(r.err_newton));
  line("Control prediction, votes", (r) => fmtInt.format(r.control));
  line("Control error, log10", (r) => fmtErr(r.err_control));
  line("Closer to the simulated cost", closer);
}

function renderLadder(): void {
  const all = rows.flatMap((r) => [r.err_newton, r.err_control]);
  const lo = Math.min(-0.1, Math.floor(Math.min(...all) * 10) / 10);
  const hi = Math.max(0.1, Math.ceil(Math.max(...all) * 10) / 10);
  const x = (v: number) => 2 + ((v - lo) / (hi - lo)) * 96;
  const margin = data.margin_log10 as number;
  ladder.replaceChildren();
  const axis = el("li", "ladder-axis");
  axis.setAttribute("aria-hidden", "true");
  axis.innerHTML = `<span class="rk"></span><span class="nm">log10 of predicted over simulated</span><span class="strip"><span class="tick" style="left:${x(lo)}%">\u2212${Math.abs(lo).toFixed(1)}</span><span class="tick" style="left:${x(0)}%">0</span><span class="tick" style="left:${x(hi)}%">+${hi.toFixed(1)}</span></span>`;
  ladder.append(axis);
  for (const r of rows) {
    const li = el("li");
    const btn = el("button", "rung");
    btn.type = "button";
    btn.dataset.model = r.model;
    const left = Math.min(x(r.err_newton), x(r.err_control));
    const right = Math.max(x(r.err_newton), x(r.err_control));
    btn.innerHTML = `<span class="rk">${r.rank}</span><span class="nm">${r.model}</span><span class="strip"><span class="band" style="left:${x(-margin)}%;width:${x(margin) - x(-margin)}%"></span><span class="spine" style="left:${x(0)}%"></span><span class="join" style="left:${left}%;width:${right - left}%"></span><span class="mk control" style="left:${x(r.err_control)}%"></span><span class="mk newton" style="left:${x(r.err_newton)}%"></span></span><span class="sr">Newton ${fmtErr(r.err_newton)} log10, control ${fmtErr(r.err_control)} log10, closer: ${closer(r)}</span>`;
    btn.addEventListener("click", () => select(r.model, compareSel.value));
    li.append(btn);
    ladder.append(li);
  }
}

function renderClaims(): void {
  const list = document.querySelector("#claims-list")!;
  list.replaceChildren(...data.claims.map((c) => el("li", undefined, `${c.id}: ${c.text}`)));
}

function select(model: string, compare: string): void {
  const a = byModel(model);
  let b = byModel(compare);
  if (b.model === a.model) b = rows.find((r) => r.model !== a.model)!;
  caseSel.value = a.model;
  compareSel.value = b.model;
  renderCard(a);
  renderInspector(a, b);
  ladder.querySelectorAll<HTMLButtonElement>(".rung").forEach((btn) => {
    btn.classList.toggle("selected", btn.dataset.model === a.model);
    btn.classList.toggle("compared", btn.dataset.model === b.model);
    btn.setAttribute("aria-pressed", String(btn.dataset.model === a.model));
  });
  writePrefs(PREFS_KEY, { model: a.model, compare: b.model });
}

function render(d: StudyData): void {
  data = d;
  rows = (d.rows as Row[]).slice().sort((p, q) => p.rank - q.rank);
  const opts = rows.map((r) => `<option value="${r.model}">${r.rank}. ${r.model}</option>`).join("");
  caseSel.innerHTML = opts;
  compareSel.innerHTML = opts;
  renderLadder();
  renderClaims();
  const prefs = readPrefs<Prefs>(PREFS_KEY, { model: rows[0].model, compare: rows[1].model });
  select(typeof prefs.model === "string" ? prefs.model : rows[0].model, typeof prefs.compare === "string" ? prefs.compare : rows[1].model);
  setupPlayback();
}

function setupPlayback(): void {
  const play = document.querySelector<HTMLButtonElement>("#play")!;
  const state = document.querySelector<HTMLElement>("#playstate")!;
  const note = document.querySelector<HTMLElement>("#reduced-note")!;
  const applyReduced = () => { play.hidden = reducedMotion.matches; note.hidden = !reducedMotion.matches; };
  applyReduced();
  reducedMotion.addEventListener("change", applyReduced);
  if (playback) return;
  let playing = false;
  playback = new Playback(rows.length, 600, (i) => select(rows[i].model, compareSel.value), (s) => {
    playing = s === "playing";
    state.textContent = s;
    play.textContent = s === "playing" ? "Pause" : s === "done" ? "Start again" : "Step through the cohort";
  });
  play.addEventListener("click", () => {
    if (playing) { playback!.pause(); return; }
    if (state.textContent === "done") playback!.reset();
    playback!.play();
  });
}

caseSel.addEventListener("change", () => select(caseSel.value, compareSel.value));
compareSel.addEventListener("change", () => select(caseSel.value, compareSel.value));
document.querySelector("#export")!.addEventListener("click", () => {
  const a = byModel(caseSel.value);
  const b = byModel(compareSel.value);
  const safe = a.model.replace(/[^a-z0-9.-]+/gi, "_");
  downloadJson(`climb-case-${safe}.json`, { source: data.source, case: { ...a, closer: closer(a) }, compare: { ...b, closer: closer(b) } }, data, data.row_claim_ids as string[]);
});

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const d = await loadData();
    render(d);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
