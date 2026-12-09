import { TILE, createBody, stepBody, consumeSteps } from "./engine/physics.js";
import { parseLevel, createWorld } from "./engine/level.js";
import { useSwitch, touching, respawnPoint } from "./engine/rules.js";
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
  reactor: null,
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
async function api(path, options = {}) {
  const res = await fetch(path, { headers: { "Content-Type": "application/json" }, ...options });
  const body = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(body.messages?.join(" ") || body.error || res.statusText);
  return body;
}

async function save(partial) {
  try {
    await api("/api/progress", { method: "PUT", body: JSON.stringify(partial) });
  } catch (err) {
    say("msg.saveFailed", { error: err.message });
  }
}

async function checkReactor() {
  try {
    state.reactor = await api("/api/systems/reactor_triage/status");
  } catch (err) {
    state.reactor = { online: false, error: err.message };
  }
  renderStatus();
  return state.reactor;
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
  if (!state.rescued.has("crew-ines")) return "0";
  if (!state.rescued.has("crew-malik")) return "1";
  return "done";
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
  document.getElementById("rescued-count").textContent = `${state.rescued.size} / ${level.crew.length}`;
  renderStatus();
}

function renderStatus() {
  const el = document.getElementById("system-status");
  if (!state.reactor) {
    el.textContent = t("ui.statusUnknown");
    el.dataset.state = "unknown";
  } else {
    el.textContent = `reactor_triage: ${t(state.reactor.online ? "ui.statusOnline" : "ui.statusOffline")}`;
    el.dataset.state = state.reactor.online ? "online" : "offline";
  }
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
    save({ rescued: [...state.rescued] });
    say(state.rescued.size === level.crew.length ? "msg.allRescued" : "msg.rescued");
    renderPanel();
  }

  if (state.useQueued) {
    state.useQueued = false;
    interact();
  }
}

async function interact() {
  const p = state.player;
  if (level.terminal && touching(p, [level.terminal], 8)) {
    const status = await checkReactor();
    if (status.online) say("msg.terminalOnline", { name: status.details.restore_switch });
    else say("msg.terminalOffline", { error: status.details?.reason || status.error });
    return;
  }
  const sw = touching(p, level.switches, 8);
  if (!sw) return;
  const status = sw.kind === "reactor" ? await checkReactor() : null;
  const outcome = useSwitch(sw, status);
  say(outcome.message, outcome.vars);
  if (outcome.open && !state.openDoors.has(outcome.open)) {
    state.openDoors.add(outcome.open);
    world = createWorld(level, state.openDoors);
    save({ openedDoors: [...state.openDoors] });
  }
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

  if (level.terminal) {
    const tm = level.terminal;
    const color = !state.reactor ? COLORS.ice : state.reactor.online ? COLORS.oxygen : COLORS.coral;
    ctx.fillStyle = COLORS.panel;
    ctx.fillRect(tm.x + 2, tm.y + 6, TILE - 4, TILE - 6);
    ctx.fillStyle = color;
    ctx.fillRect(tm.x + 6, tm.y + 10, TILE - 12, 10);
    ctx.font = "10px ui-monospace, monospace";
    ctx.fillText("DIAG", tm.x + 4, tm.y);
  }

  ctx.font = "9px ui-monospace, monospace";
  for (const s of level.switches) {
    const on = s.kind === "airlock" ? state.openDoors.has("airlock-door") : state.openDoors.has("power-door") && state.reactor?.details?.restore_switch === s.id;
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
document.getElementById("check-btn").addEventListener("click", checkReactor);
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
  progress.rescued.forEach((id) => state.rescued.add(id));
  progress.openedDoors.forEach((id) => state.openDoors.add(id));
  world = createWorld(level, state.openDoors);
  if (progress.checkpoint) {
    state.checkpoint = progress.checkpoint;
    backToCheckpoint();
  }
  setPaused(false);
  renderPanel();
  checkReactor();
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
