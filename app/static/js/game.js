import { TILE, createBody, stepBody, consumeSteps } from "./engine/physics.js";
import { parseLevel, createWorld } from "./engine/level.js";
import {
  useSwitch,
  touching,
  respawnPoint,
  activeMission,
  canOpenDoor,
  acknowledges,
} from "./engine/rules.js";
import { loadLanguage, t, currentLanguage, LANGUAGES } from "./i18n.js";

const DT = 1 / 60;
const COLORS = {
  hull: "#142C46",
  panel: "#294C68",
  ice: "#E7F2F7",
  oxygen: "#59C8D6",
  amber: "#EAB45F",
  coral: "#D97468",
};

const canvas = document.getElementById("game");
const ctx = canvas.getContext("2d");
const toast = document.getElementById("toast");
const level = parseLevel();

const state = {
  player: createBody(level.spawn.x, level.spawn.y),
  checkpoint: null,
  openDoors: new Set(),
  rescued: new Set(),
  missions: [],
  statuses: {},
  busy: false,
  paused: false,
  keys: new Set(),
  jumpQueued: false,
  useQueued: false,
  clock: { acc: 0 },
  last: performance.now(),
  hazardCooldown: 0,
};
let world = createWorld(level, state.openDoors);

// ---------- server ----------
// Errors carry `uncertain` when the server may have applied the request anyway
// (network failure or 5xx), so callers can reconcile by reading progress.
async function api(path, options = {}) {
  let res;
  try {
    res = await fetch(path, { headers: { "Content-Type": "application/json" }, ...options });
  } catch (err) {
    throw Object.assign(new Error(err.message), { uncertain: true });
  }
  const body = await res.json().catch(() => ({}));
  if (!res.ok) {
    const err = new Error(body.messages?.join(" ") || body.error || res.statusText);
    throw Object.assign(err, { status: res.status, uncertain: res.status >= 500 });
  }
  return body;
}

// Writes run one at a time. Rescue/door snapshots are built when the write
// starts, so they always carry the latest local facts (including rescues
// whose earlier write failed) and never send an older list after a newer one.
let saveChain = Promise.resolve();
function enqueueSave(build) {
  const run = saveChain.then(() => api("/api/progress", { method: "PUT", body: JSON.stringify(build()) }));
  saveChain = run.catch(() => {});
  return run;
}

const snapshot = () => ({ rescued: [...state.rescued], openedDoors: [...state.openDoors] });

function save(partial) {
  return enqueueSave(() => partial).catch((err) => say("msg.saveFailed", { error: err.message }));
}

function saveSnapshot() {
  return enqueueSave(snapshot).catch((err) => say("msg.saveFailed", { error: err.message }));
}

const statusRequests = {};
async function checkSystem(system) {
  const ticket = (statusRequests[system] = (statusRequests[system] ?? 0) + 1);
  let status;
  try {
    status = await api(`/api/systems/${encodeURIComponent(system)}/status`);
  } catch (err) {
    status = { system, online: false, error: err.message };
  }
  // Ignore a response if a newer check for the same system was started.
  if (ticket === statusRequests[system]) {
    state.statuses[system] = status;
    renderStatus();
  }
  return status;
}

const missionSystems = () => state.missions.filter((m) => m.system).map((m) => m.system);

function toolbarSystem() {
  const mission = activeMission(state.missions, state.rescued, state.openDoors);
  if (mission?.system) return mission.system;
  if (mission) return "reactor_triage"; // tutorial preview
  return missionSystems().at(-1) ?? "reactor_triage";
}

// ---------- messages & panel ----------
let toastTimer;
function say(key, vars) {
  toast.textContent = t(key, vars);
  toast.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => (toast.hidden = true), 4500);
}

function currentMission() {
  if (!state.missions.length) return "0";
  const mission = activeMission(state.missions, state.rescued, state.openDoors);
  return mission ? String(mission.id) : "done";
}

function list(el, items) {
  el.replaceChildren(
    ...(Array.isArray(items) ? items : []).map((text) => {
      const li = document.createElement("li");
      li.textContent = text;
      return li;
    })
  );
}

function renderPanel() {
  const id = currentMission();
  document.getElementById("mission-title").textContent = t(`mission.${id}.title`);
  document.getElementById("mission-story").textContent = t(`mission.${id}.story`);
  const details = document.getElementById("mission-details");
  details.hidden = id === "done";
  document.getElementById("system-controls").hidden = id === "0";
  if (id !== "done") {
    document.getElementById("mission-objective").textContent = t(`mission.${id}.objective`);
    list(document.getElementById("mission-features"), t(`mission.${id}.features`));
    list(document.getElementById("mission-files"), t(`mission.${id}.files`));
    list(document.getElementById("mission-prompts"), t(`mission.${id}.prompts`));
    list(document.getElementById("mission-hints"), t(`mission.${id}.hints`));
    document.getElementById("mission-expected").textContent = t(`mission.${id}.expected`);
    document.getElementById("mission-check").textContent = t(`mission.${id}.check`);
    document.getElementById("mission-solution").textContent = t(`mission.${id}.solution`);
  }
  const saved = level.crew.filter((c) => state.rescued.has(c.id)).length;
  document.getElementById("rescued-count").textContent = `${saved} / ${level.crew.length}`;
  renderStatus();
}

function renderStatus() {
  const el = document.getElementById("system-status");
  const system = toolbarSystem();
  const status = state.statuses[system];
  if (!status) {
    el.textContent = `${system}: ${t("ui.statusUnknown")}`;
    el.dataset.state = "unknown";
  } else {
    el.textContent = `${system}: ${t(status.online ? "ui.statusOnline" : "ui.statusOffline")}`;
    el.dataset.state = status.online ? "online" : "offline";
  }
  el.dataset.system = system;
}

// ---------- simulation ----------
function update() {
  const p = state.player;
  const input = {
    left: state.keys.has("ArrowLeft") || state.keys.has("KeyA"),
    right: state.keys.has("ArrowRight") || state.keys.has("KeyD"),
    jumpHeld: state.keys.has("Space") || state.keys.has("KeyW") || state.keys.has("ArrowUp"),
    jumpPressed: state.jumpQueued,
  };
  state.jumpQueued = false;
  stepBody(p, input, world, DT);

  state.hazardCooldown = Math.max(0, state.hazardCooldown - DT);
  if (state.hazardCooldown === 0 && touching(p, level.hazards)) {
    const point = respawnPoint(level, state.checkpoint);
    Object.assign(p, { x: point.x, y: point.y, vx: 0, vy: 0 });
    state.hazardCooldown = 0.5;
    say("msg.hazard");
  }

  const cp = touching(p, level.checkpoints);
  if (cp) {
    const point = { x: cp.x + 5, y: cp.y + 2 };
    if (!state.checkpoint || state.checkpoint.x !== point.x) {
      state.checkpoint = point;
      save({ checkpoint: point });
      say("msg.checkpoint");
    }
  }

  const crew = touching(p, level.crew.filter((c) => !state.rescued.has(c.id)));
  if (crew) {
    state.rescued.add(crew.id);
    saveSnapshot();
    const all = level.crew.every((c) => state.rescued.has(c.id));
    say(all ? "msg.allRescued" : "msg.rescued");
    renderPanel();
  }

  if (state.useQueued) {
    state.useQueued = false;
    interact();
  }
}

function openDoor(id) {
  if (state.openDoors.has(id)) return;
  state.openDoors.add(id);
  world = createWorld(level, state.openDoors);
  saveSnapshot();
}

// One interaction at a time: a second E press while a check or the final
// save is in flight is ignored instead of starting a parallel attempt.
async function interact() {
  if (state.busy) {
    say("msg.busy");
    return;
  }
  state.busy = true;
  try {
    await runInteraction();
  } finally {
    state.busy = false;
  }
}

function sayOutcome(outcome) {
  const vars = { ...outcome.vars };
  if (vars.mission !== undefined) vars.mission = t(`mission.${vars.mission}.title`);
  say(outcome.message, vars);
}

async function runInteraction() {
  const p = state.player;
  const terminal = touching(p, level.terminals, 8);
  if (terminal) return useTerminal(terminal);
  const sw = touching(p, level.switches, 8);
  if (!sw) return;
  const status = sw.kind === "reactor" ? await checkSystem("reactor_triage") : null;
  const outcome = useSwitch(sw, status);
  say(outcome.message, outcome.vars);
  if (outcome.open) openDoor(outcome.open);
}

async function useTerminal(terminal) {
  if (terminal.system === "reactor_triage") {
    const status = await checkSystem("reactor_triage");
    if (status.online) say("msg.terminalOnline", { name: status.details.restore_switch });
    else say("msg.terminalOffline", { error: status.details?.reason || status.error });
    return;
  }
  const mission = state.missions.find((m) => m.system === terminal.system);
  const door = mission?.doors?.[0];
  if (!door) return say("msg.unknownDevice");
  if (state.openDoors.has(door)) return say("msg.doorAlreadyOpen");
  if (mission.completion === "evacuation") return evacuate(door);

  // Check prerequisites before calling Python so out-of-order presses stay cheap.
  const early = canOpenDoor(door, state.missions, state.rescued, state.openDoors, { [terminal.system]: { online: true } });
  if (!early.open) return sayOutcome(early);
  const status = await checkSystem(terminal.system);
  const outcome = canOpenDoor(door, state.missions, state.rescued, state.openDoors, { [terminal.system]: status });
  if (!outcome.open) {
    say("msg.systemOffline", { system: terminal.system, error: status.details?.reason || status.error || "" });
    return;
  }
  sayOutcome(outcome);
  openDoor(door);
  renderPanel();
}

// Final exit: fresh checks of every system, then one PUT with the complete
// rescue/door snapshot. The exit opens only when the server acknowledges it.
async function evacuate(door) {
  const prereq = canOpenDoor(door, state.missions, state.rescued, state.openDoors, Object.fromEntries(missionSystems().map((s) => [s, { online: true }])));
  if (!prereq.open) return sayOutcome(prereq);

  say("msg.evacChecking");
  await saveChain;
  const fresh = {};
  for (const [i, status] of (await Promise.all(missionSystems().map(checkSystem))).entries()) {
    fresh[missionSystems()[i]] = status;
  }
  const outcome = canOpenDoor(door, state.missions, state.rescued, state.openDoors, fresh);
  sayOutcome(outcome);
  if (!outcome.open) return;

  const facts = { rescued: [...state.rescued], openedDoors: [...new Set([...state.openDoors, door])] };
  let saved = null;
  let failure = "";
  try {
    saved = await enqueueSave(() => facts);
  } catch (err) {
    failure = err.message;
    if (err.uncertain) {
      // The write may have landed; read progress back instead of guessing.
      try {
        saved = await api("/api/progress");
      } catch (readErr) {
        failure = readErr.message;
      }
    }
  }
  if (!acknowledges(saved, facts.rescued, facts.openedDoors)) {
    say("msg.evacSaveFailed", { error: failure || t("msg.notAcknowledged") });
    return;
  }
  state.openDoors.add(door);
  world = createWorld(level, state.openDoors);
  say("msg.evacSuccess");
  renderPanel();
}

// ---------- rendering ----------
function render() {
  const p = state.player;
  const viewW = canvas.width;
  const camX = Math.max(0, Math.min(p.x + p.w / 2 - viewW / 2, level.width * TILE - viewW));

  const sky = ctx.createLinearGradient(0, 0, 0, canvas.height);
  sky.addColorStop(0, "#0B1B2D");
  sky.addColorStop(1, COLORS.hull);
  ctx.fillStyle = sky;
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  ctx.save();
  ctx.translate(-Math.round(camX), 0);

  // Back wall rivets for depth.
  ctx.fillStyle = "rgba(231,242,247,0.06)";
  for (let x = 0; x < level.width * TILE; x += 64) {
    for (let y = 48; y < 11 * TILE; y += 64) ctx.fillRect(x + 16, y, 3, 3);
  }

  level.rows.forEach((row, ty) => {
    [...row].forEach((ch, tx) => {
      if (ch !== "#") return;
      const x = tx * TILE;
      const y = ty * TILE;
      ctx.fillStyle = COLORS.panel;
      ctx.fillRect(x, y, TILE, TILE);
      ctx.strokeStyle = "rgba(231,242,247,0.18)";
      ctx.strokeRect(x + 0.5, y + 0.5, TILE - 1, TILE - 1);
    });
  });

  for (const [id, tiles] of Object.entries(level.doors)) {
    const open = state.openDoors.has(id);
    for (const d of tiles) {
      if (open) {
        ctx.strokeStyle = COLORS.oxygen;
        ctx.setLineDash([4, 4]);
        ctx.strokeRect(d.x + 4, d.y, TILE - 8, TILE);
        ctx.setLineDash([]);
      } else {
        ctx.fillStyle = id === "power-door" ? COLORS.coral : COLORS.amber;
        ctx.fillRect(d.x + 4, d.y, TILE - 8, TILE);
        ctx.fillStyle = COLORS.hull;
        ctx.fillRect(d.x + 14, d.y + 4, 4, TILE - 8);
      }
    }
  }

  ctx.fillStyle = COLORS.coral;
  for (const h of level.hazards) {
    ctx.beginPath();
    for (let i = 0; i <= 4; i++) ctx.lineTo(h.x + i * 8, h.y + (i % 2 ? 0 : h.h));
    ctx.lineTo(h.x + TILE, h.y + h.h);
    ctx.fill();
  }

  for (const c of level.checkpoints) {
    const active = state.checkpoint && state.checkpoint.x === c.x + 5;
    ctx.fillStyle = active ? COLORS.oxygen : "rgba(89,200,214,0.35)";
    ctx.fillRect(c.x + 14, c.y + 4, 3, TILE - 4);
    ctx.fillRect(c.x + 17, c.y + 4, 11, 8);
  }

  ctx.font = "10px ui-monospace, monospace";
  for (const tm of level.terminals) {
    const status = state.statuses[tm.system];
    const color = !status ? COLORS.ice : status.online ? COLORS.oxygen : COLORS.coral;
    ctx.fillStyle = COLORS.panel;
    ctx.fillRect(tm.x + 2, tm.y + 6, TILE - 4, TILE - 6);
    ctx.fillStyle = color;
    ctx.fillRect(tm.x + 6, tm.y + 10, TILE - 12, 10);
    ctx.fillText(t(`ui.terminal.${tm.system}`), tm.x - 4, tm.y);
  }

  if (level.shuttle) {
    const sh = level.shuttle;
    ctx.fillStyle = COLORS.ice;
    ctx.fillRect(sh.x - 8, sh.y + 8, TILE + 16, TILE - 8);
    ctx.fillStyle = COLORS.oxygen;
    ctx.fillRect(sh.x, sh.y + 12, 10, 6);
    ctx.fillRect(sh.x + 14, sh.y + 12, 10, 6);
    ctx.font = "10px ui-monospace, monospace";
    ctx.fillText(t("ui.shuttle"), sh.x - 8, sh.y);
  }

  ctx.font = "9px ui-monospace, monospace";
  const reactor = state.statuses.reactor_triage;
  for (const s of level.switches) {
    const on = s.kind === "airlock" ? state.openDoors.has("airlock-door") : state.openDoors.has("power-door") && reactor?.details?.restore_switch === s.id;
    ctx.fillStyle = COLORS.ice;
    ctx.fillRect(s.x + 8, s.y + 12, 16, 20);
    ctx.fillStyle = on ? COLORS.oxygen : COLORS.amber;
    ctx.fillRect(s.x + 14, s.y + (on ? 6 : 16), 4, 12);
    if (s.kind === "reactor") {
      ctx.fillStyle = COLORS.ice;
      ctx.fillText(s.id.replace("coolant-", ""), s.x - 10, s.y - 2);
    }
  }

  for (const c of level.crew) {
    if (state.rescued.has(c.id)) continue;
    drawAstronaut(c.x + 6, c.y + 2, COLORS.amber, (performance.now() / 400) % (Math.PI * 2));
  }

  drawAstronaut(p.x, p.y, COLORS.ice, 0, COLORS.oxygen);
  ctx.restore();

  if (state.paused) {
    ctx.fillStyle = "rgba(11,27,45,0.7)";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = COLORS.ice;
    ctx.font = "bold 28px system-ui, sans-serif";
    ctx.textAlign = "center";
    ctx.fillText(t("ui.paused"), canvas.width / 2, canvas.height / 2);
    ctx.textAlign = "start";
  }
}

function drawAstronaut(x, y, suit, wave = 0, visor = COLORS.hull) {
  ctx.fillStyle = suit;
  ctx.fillRect(x + 3, y + 12, 16, 14);
  ctx.fillRect(x + 4, y + 26, 5, 4);
  ctx.fillRect(x + 13, y + 26, 5, 4);
  ctx.beginPath();
  ctx.arc(x + 11, y + 8, 8, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = visor;
  ctx.fillRect(x + 7, y + 5, 9, 5);
  if (wave) {
    ctx.fillStyle = suit;
    ctx.fillRect(x + 18, y + 8 + Math.sin(wave) * 3, 4, 8);
  }
}

// ---------- loop & input ----------
function frame(now) {
  const elapsed = Math.min((now - state.last) / 1000, 0.25);
  state.last = now;
  if (!state.paused) {
    const steps = consumeSteps(state.clock, elapsed, DT);
    for (let i = 0; i < steps; i++) update();
  }
  render();
  requestAnimationFrame(frame);
}

function setPaused(value) {
  state.paused = value;
  document.getElementById("pause-btn").textContent = t(value ? "ui.resume" : "ui.pause");
}

function backToCheckpoint() {
  const point = respawnPoint(level, state.checkpoint);
  Object.assign(state.player, { x: point.x, y: point.y, vx: 0, vy: 0 });
}

const JUMP_KEYS = ["Space", "KeyW", "ArrowUp"];
window.addEventListener("keydown", (e) => {
  if (e.target instanceof HTMLSelectElement || e.target instanceof HTMLButtonElement) {
    if (e.code === "Space" || e.code === "Enter") return;
  }
  if (["Space", "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"].includes(e.code)) e.preventDefault();
  if (JUMP_KEYS.includes(e.code) && !e.repeat) state.jumpQueued = true;
  if (e.code === "KeyE" && !e.repeat) state.useQueued = true;
  if ((e.code === "KeyP" || e.code === "Escape") && !e.repeat) setPaused(!state.paused);
  if (e.code === "KeyR" && !e.repeat) backToCheckpoint();
  state.keys.add(e.code);
});
window.addEventListener("keyup", (e) => state.keys.delete(e.code));
window.addEventListener("blur", () => state.keys.clear());

document.getElementById("pause-btn").addEventListener("click", () => setPaused(!state.paused));
document.getElementById("restart-btn").addEventListener("click", backToCheckpoint);
const checkBtn = document.getElementById("check-btn");
checkBtn.addEventListener("click", async () => {
  if (checkBtn.disabled) return;
  checkBtn.disabled = true;
  try {
    await checkSystem(toolbarSystem());
  } finally {
    checkBtn.disabled = false;
  }
});
document.getElementById("reset-btn").addEventListener("click", async () => {
  if (!window.confirm(t("ui.resetConfirm"))) return;
  await api("/api/progress", { method: "DELETE" });
  window.location.reload();
});

const langSelect = document.getElementById("lang-select");
langSelect.addEventListener("change", async () => {
  await loadLanguage(langSelect.value);
  setPaused(state.paused);
  renderPanel();
  save({ language: currentLanguage() });
});

async function start() {
  let progress = { language: "en", checkpoint: null, rescued: [], openedDoors: [] };
  try {
    progress = await api("/api/progress");
  } catch {
    await loadLanguage("en");
    say("msg.loadFailed");
  }
  const lang = await loadLanguage(LANGUAGES.includes(progress.language) ? progress.language : "en");
  langSelect.value = lang;
  try {
    state.missions = (await api("/api/missions")).missions ?? [];
  } catch {
    say("msg.loadFailed");
  }
  progress.rescued.forEach((id) => state.rescued.add(id));
  progress.openedDoors.forEach((id) => state.openDoors.add(id));
  world = createWorld(level, state.openDoors);
  if (progress.checkpoint) {
    state.checkpoint = progress.checkpoint;
    backToCheckpoint();
  }
  setPaused(false);
  renderPanel();
  checkSystem(toolbarSystem());
  if (toolbarSystem() !== "reactor_triage") checkSystem("reactor_triage");
  requestAnimationFrame(frame);
}

// Small hook for automated browser tests and facilitators' demos.
window.labGame = {
  state,
  level,
  teleport(x, y) {
    Object.assign(state.player, { x, y, vx: 0, vy: 0 });
  },
  use: () => interact(),
  isDoorOpen: (id) => state.openDoors.has(id),
};

start();
