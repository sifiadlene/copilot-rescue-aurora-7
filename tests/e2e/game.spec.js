// End-to-end checks. The server runs with LAB_SYSTEMS_DIR=solutions, so the
// reactor is repaired; the offline case is simulated with a routed response.
import { test, expect } from "@playwright/test";

const TILE = 32;
const at = (tx, ty) => ({ x: tx * TILE + 5, y: ty * TILE + 2 });

async function openGame(page) {
  await page.request.delete("/api/progress");
  await page.goto("/");
  await page.waitForFunction(() => window.labGame && document.getElementById("mission-title").textContent.length > 0);
  await page.locator("#game").click();
}

async function teleport(page, tx, ty) {
  const { x, y } = at(tx, ty);
  await page.evaluate(([x, y]) => window.labGame.teleport(x, y), [x, y]);
}

const doorOpen = (page, id) => page.evaluate((id) => window.labGame.isDoorOpen(id), id);

test("tutorial: the airlock opens and Inès is rescued without reactor diagnostics", async ({ page }) => {
  await page.route("**/api/systems/reactor_triage/status", offline("reactor_triage"));
  await openGame(page);
  await expect(page.locator("#mission-title")).toHaveText("Tutorial · Airlock");
  await expect(page.locator("#system-status")).toBeHidden();
  await expect(page.locator("#check-btn")).toBeHidden();
  expect(await doorOpen(page, "airlock-door")).toBe(false);

  await teleport(page, 17, 8);
  await page.keyboard.press("e");
  await expect.poll(() => doorOpen(page, "airlock-door")).toBe(true);

  await teleport(page, 20, 11);
  await page.keyboard.down("ArrowRight");
  await expect(page.locator("#rescued-count")).toHaveText("1 / 6", { timeout: 5000 });
  await page.keyboard.up("ArrowRight");
  await expect(page.locator("#mission-title")).toHaveText("Chapter 1 · Reactor diagnostics");
  await expect(page.locator("#system-status")).toHaveAttribute("data-state", "offline");
  await expect(page.locator("#check-btn")).toBeVisible();
});

test("closed airlock door blocks the player", async ({ page }) => {
  await openGame(page);
  await teleport(page, 19, 11);
  await page.keyboard.down("ArrowRight");
  await page.waitForTimeout(1200);
  await page.keyboard.up("ArrowRight");
  const x = await page.evaluate(() => window.labGame.state.player.x);
  expect(x).toBeLessThan(22 * TILE);
});

test("a short jump clears the tutorial spark tile with real movement", async ({ page }) => {
  await openGame(page);
  await teleport(page, 11, 11);

  const player = () => page.evaluate(() => {
    const { x, onGround } = window.labGame.state.player;
    return { x, onGround };
  });
  await expect.poll(async () => (await player()).onGround).toBe(true);
  await page.keyboard.down("ArrowRight");
  try {
    await page.keyboard.down("Space");
    await page.waitForTimeout(100);
    await page.keyboard.up("Space");
    await expect.poll(async () => {
      const { x, onGround } = await player();
      return x >= 14 * TILE && onGround;
    }).toBe(true);
  } finally {
    await page.keyboard.up("ArrowRight");
  }
});

test("chapter 1: repaired diagnostics name the switch that opens the power door", async ({ page }) => {
  await openWithProgress(page, { rescued: ["crew-ines"], openedDoors: ["airlock-door"] });
  await expect(page.locator("#system-status")).toHaveAttribute("data-state", "online");

  await teleport(page, 36, 11);
  await page.keyboard.press("e");
  await expect(page.locator("#toast")).toContainText("not the fault");
  expect(await doorOpen(page, "power-door")).toBe(false);

  await teleport(page, 40, 11);
  await page.keyboard.press("e");
  await expect.poll(() => doorOpen(page, "power-door")).toBe(true);
  await expect(page.locator("#toast")).toContainText("coolant-pump-b");

  await teleport(page, 48, 11);
  await page.keyboard.down("ArrowRight");
  await expect.poll(() => page.evaluate(() => window.labGame.state.rescued.has("crew-malik")), { timeout: 8000 }).toBe(true);
  await page.keyboard.up("ArrowRight");
  await page.screenshot({ path: "test-results/chapter1-power-door-open.png" });
});

test("chapter 1: offline diagnostics keep the power door sealed", async ({ page }) => {
  await page.route("**/api/systems/reactor_triage/status", (route) =>
    route.fulfill({ json: { system: "reactor_triage", online: false, error: "wrong_result" } })
  );
  await openWithProgress(page, { rescued: ["crew-ines"], openedDoors: ["airlock-door"] });
  await expect(page.locator("#system-status")).toHaveAttribute("data-state", "offline");
  await teleport(page, 40, 11);
  await page.keyboard.press("e");
  await expect(page.locator("#toast")).toContainText("Diagnostics offline");
  expect(await doorOpen(page, "power-door")).toBe(false);
});

test("hazard sends the player back to the checkpoint", async ({ page }) => {
  await openGame(page);
  await teleport(page, 4, 11);
  await page.waitForTimeout(200);
  await teleport(page, 13, 10);
  await expect(page.locator("#toast")).toContainText("checkpoint", { ignoreCase: true });
  await expect.poll(() => page.evaluate(() => Math.round(window.labGame.state.player.x))).toBe(4 * TILE + 5);
});

test("language switch to French (Canada) persists after reload", async ({ page }) => {
  await openGame(page);
  await page.locator("#lang-select").selectOption("fr-CA");
  await expect(page.locator("#mission-title")).toHaveText("Tutoriel · Sas");
  await expect(page.locator("html")).toHaveAttribute("lang", "fr-CA");
  await page.reload();
  await expect(page.locator("#mission-title")).toHaveText("Tutoriel · Sas");
  await expect(page.locator("#lang-select")).toHaveValue("fr-CA");
  await page.screenshot({ path: "test-results/tutorial-fr-CA.png" });
});

test("pause freezes the simulation", async ({ page }) => {
  await openGame(page);
  await page.keyboard.press("p");
  await expect(page.locator("#pause-btn")).toHaveText("Resume");
  const before = await page.evaluate(() => window.labGame.state.player.x);
  await page.keyboard.down("ArrowRight");
  await page.waitForTimeout(400);
  await page.keyboard.up("ArrowRight");
  expect(await page.evaluate(() => window.labGame.state.player.x)).toBe(before);
});

const ALL_CREW = ["crew-ines", "crew-malik", "crew-02", "crew-03", "crew-04", "crew-05"];
const EARLY_DOORS = ["airlock-door", "power-door", "docking-door", "thruster-door", "navigation-door", "rescue-door"];

async function openWithProgress(page, progress) {
  await page.request.delete("/api/progress");
  await page.request.put("/api/progress", { data: progress });
  await page.goto("/");
  await page.waitForFunction(() => window.labGame && document.getElementById("mission-title").textContent.length > 0);
  await page.locator("#game").click();
}

test("old two-rescue save advances to chapter 2 and the docking terminal opens its door", async ({ page }) => {
  await openWithProgress(page, { rescued: ["crew-ines", "crew-malik"], openedDoors: ["airlock-door", "power-door"] });
  await expect(page.locator("#mission-title")).toHaveText(/^Chapter 2/);
  await expect(page.locator("#rescued-count")).toHaveText("2 / 6");
  await expect(page.locator("#system-status")).toHaveAttribute("data-system", "docking_control");
  expect(await doorOpen(page, "power-door")).toBe(true);

  await teleport(page, 89, 11);
  await page.keyboard.press("e");
  await expect(page.locator("#toast")).toContainText("Locked");
  expect(await doorOpen(page, "thruster-door")).toBe(false);

  await teleport(page, 73, 11);
  await page.keyboard.press("e");
  await expect.poll(() => doorOpen(page, "docking-door")).toBe(true);
});

test("final exit opens only after the evacuation snapshot is saved", async ({ page }) => {
  await openWithProgress(page, { rescued: ALL_CREW, openedDoors: EARLY_DOORS });
  await expect(page.locator("#mission-title")).toHaveText(/^Chapter 6/);
  let reject = true;
  await page.route("**/api/progress", (route) =>
    route.request().method() === "PUT" && reject
      ? route.fulfill({ status: 400, json: { error: "invalid_progress", messages: ["rejected"] } })
      : route.continue()
  );
  await teleport(page, 134, 11);
  await page.keyboard.press("e");
  await expect(page.locator("#toast")).toContainText("press E to try again", { timeout: 10000 });
  expect(await doorOpen(page, "evacuation-door")).toBe(false);

  reject = false;
  await page.keyboard.press("e");
  await expect(page.locator("#mission-title")).toHaveText("Station evacuated", { timeout: 10000 });
  expect(await doorOpen(page, "evacuation-door")).toBe(true);
  const saved = await (await page.request.get("/api/progress")).json();
  expect(saved.openedDoors).toContain("evacuation-door");
  expect(saved.rescued).toEqual([...ALL_CREW].sort());
  await page.reload();
  await expect(page.locator("#mission-title")).toHaveText("Station evacuated");
  await expect(page.locator("#rescued-count")).toHaveText("6 / 6");
  expect(await doorOpen(page, "evacuation-door")).toBe(true);
});

const GATES = [
  { chapter: 2, system: "docking_control", door: "docking-door", tx: 73 },
  { chapter: 3, system: "thruster_controls", door: "thruster-door", tx: 89 },
  { chapter: 4, system: "navigation_archive", door: "navigation-door", tx: 104 },
  { chapter: 5, system: "rescue_coordination", door: "rescue-door", tx: 119 },
];

const offline = (system) => (route) => route.fulfill({ json: { system, online: false, error: "wrong_result" } });
const isProgressPut = (r) => r.url().endsWith("/api/progress") && r.request().method() === "PUT";

for (const gate of GATES) {
  test(`chapter ${gate.chapter}: ${gate.system} offline keeps ${gate.door} shut, online opens it`, async ({ page }) => {
    const statusUrl = `**/api/systems/${gate.system}/status`;
    await page.route(statusUrl, offline(gate.system));
    await openWithProgress(page, { rescued: ALL_CREW.slice(0, gate.chapter), openedDoors: EARLY_DOORS.slice(0, gate.chapter) });
    await expect(page.locator("#mission-title")).toHaveText(new RegExp(`^Chapter ${gate.chapter} `));

    await teleport(page, gate.tx, 11);
    const offlineCheck = page.waitForResponse(statusUrl);
    await page.keyboard.press("e");
    await offlineCheck;
    await expect(page.locator("#toast")).toContainText(`${gate.system} OFFLINE`);
    expect(await doorOpen(page, gate.door)).toBe(false);

    await page.unroute(statusUrl);
    const saved = page.waitForResponse(isProgressPut);
    await page.keyboard.press("e");
    await expect(page.locator("#toast")).toContainText(`${gate.system} ONLINE`);
    expect(await doorOpen(page, gate.door)).toBe(true);
    expect((await (await saved).json()).openedDoors).toContain(gate.door);
  });
}

test("final exit refuses a missing rescue and an offline system", async ({ page }) => {
  await openWithProgress(page, { rescued: ALL_CREW.slice(0, 5), openedDoors: EARLY_DOORS });
  await expect(page.locator("#mission-title")).toHaveText(/^Chapter 5/);
  await teleport(page, 134, 11);
  await page.keyboard.press("e");
  await expect(page.locator("#toast")).toContainText("Locked");
  expect(await doorOpen(page, "evacuation-door")).toBe(false);

  await page.route("**/api/systems/thruster_controls/status", offline("thruster_controls"));
  await openWithProgress(page, { rescued: ALL_CREW, openedDoors: EARLY_DOORS });
  await teleport(page, 134, 11);
  await page.keyboard.press("e");
  await expect(page.locator("#toast")).toContainText("Evacuation blocked by: system:thruster_controls", { timeout: 10000 });
  expect(await doorOpen(page, "evacuation-door")).toBe(false);
  const saved = await (await page.request.get("/api/progress")).json();
  expect(saved.openedDoors).not.toContain("evacuation-door");
});

// Holds an arrow key and jumps over hazards and low walls, using the real
// physics and collision. Stops when the player reaches column `targetTx`.
async function walkTo(page, targetTx, timeout = 20000) {
  const deadline = Date.now() + timeout;
  const startTx = await page.evaluate(() => Math.floor(window.labGame.state.player.x / 32));
  const dir = targetTx >= startTx ? 1 : -1;
  const key = dir > 0 ? "ArrowRight" : "ArrowLeft";
  await page.keyboard.down(key);
  try {
    for (;;) {
      const info = await page.evaluate((dir) => {
        const { state, level } = window.labGame;
        const p = state.player;
        const front = Math.floor((dir > 0 ? p.x + p.w : p.x) / 32);
        const ahead = (d) => front + d * dir;
        const blocked = [0, 1, 2].some((d) => level.rows[11][ahead(d)] === "^" || level.rows[10][ahead(d)] === "#");
        return { tx: Math.floor(p.x / 32), blocked, ground: p.onGround };
      }, dir);
      if (dir > 0 ? info.tx >= targetTx : info.tx <= targetTx) return;
      if (Date.now() > deadline) throw new Error(`walkTo(${targetTx}) stalled at column ${info.tx}`);
      if (info.blocked && info.ground) {
        // Hold the jump: releasing early triggers the short-hop jump cut.
        await page.keyboard.down("Space");
        await page.waitForTimeout(350);
        await page.keyboard.up("Space");
      }
      await page.waitForTimeout(30);
    }
  } finally {
    await page.keyboard.up(key);
  }
}

const playerTx = (page) => page.evaluate(() => Math.floor(window.labGame.state.player.x / 32));

test("reference journey: walk through every new room, rescue everyone and evacuate", async ({ page }) => {
  test.setTimeout(120_000);
  await openWithProgress(page, { rescued: ["crew-ines", "crew-malik"], openedDoors: ["airlock-door", "power-door"] });
  await teleport(page, 52, 11);
  await expect(walkTo(page, 79, 4000)).rejects.toThrow(/stalled/);
  expect(await playerTx(page)).toBeLessThan(78);

  const stops = [
    { tx: 73, door: "docking-door", crew: "crew-02" },
    { tx: 89, door: "thruster-door", crew: "crew-03" },
    { tx: 104, door: "navigation-door", crew: "crew-04" },
    { tx: 119, door: "rescue-door", crew: "crew-05" },
  ];
  for (const stop of stops) {
    await walkTo(page, stop.tx);
    await page.keyboard.press("e");
    await expect.poll(() => doorOpen(page, stop.door), { timeout: 10000 }).toBe(true);
  }
  await walkTo(page, 134);
  for (const stop of stops) expect(await page.evaluate((id) => window.labGame.state.rescued.has(id), stop.crew)).toBe(true);
  await expect(page.locator("#rescued-count")).toHaveText("6 / 6");

  await expect(walkTo(page, 139, 3000)).rejects.toThrow(/stalled/);
  await walkTo(page, 134);
  await page.keyboard.press("e");
  await expect(page.locator("#mission-title")).toHaveText("Station evacuated", { timeout: 15000 });
  await walkTo(page, 140);
  await page.screenshot({ path: "test-results/station-evacuated.png" });

  await page.reload();
  await expect(page.locator("#mission-title")).toHaveText("Station evacuated");
  page.once("dialog", (dialog) => dialog.accept());
  await page.locator("#reset-btn").click();
  await expect(page.locator("#mission-title")).toHaveText("Tutorial · Airlock");
  await expect(page.locator("#rescued-count")).toHaveText("0 / 6");
});

test("French (Canada) shows the chapter 6 mission and the evacuation ending", async ({ page }) => {
  await openWithProgress(page, { language: "fr-CA", rescued: ALL_CREW, openedDoors: EARLY_DOORS });
  await expect(page.locator("#mission-title")).toHaveText("Chapitre 6 · Console d’évacuation");
  await teleport(page, 134, 11);
  await page.keyboard.press("e");
  await expect(page.locator("#mission-title")).toHaveText("Station évacuée", { timeout: 10000 });
  await expect(page.locator("#toast")).toContainText("Évacuation enregistrée");
});

test("a rescue whose save failed is included in the final evacuation snapshot", async ({ page }) => {
  await openWithProgress(page, { rescued: ALL_CREW.slice(0, 5), openedDoors: EARLY_DOORS });
  let fail = true;
  await page.route("**/api/progress", (route) =>
    route.request().method() === "PUT" && fail ? route.fulfill({ status: 503, json: { error: "unavailable" } }) : route.continue()
  );
  const failed = page.waitForResponse((r) => isProgressPut(r) && r.status() === 503);
  await teleport(page, 125, 11);
  await walkTo(page, 129);
  await failed;
  expect((await (await page.request.get("/api/progress")).json()).rescued).not.toContain("crew-05");

  fail = false;
  await walkTo(page, 134);
  await page.keyboard.press("e");
  await expect(page.locator("#mission-title")).toHaveText("Station evacuated", { timeout: 10000 });
  const saved = await (await page.request.get("/api/progress")).json();
  expect(saved.rescued).toContain("crew-05");
  expect(saved.openedDoors).toContain("evacuation-door");
});

test("a delayed earlier snapshot cannot overwrite the final evacuation record", async ({ page }) => {
  await openWithProgress(page, { rescued: ALL_CREW.slice(0, 5), openedDoors: EARLY_DOORS });
  const bodies = [];
  let release;
  const held = new Promise((resolve) => (release = resolve));
  let firstHeld;
  const firstSeen = new Promise((resolve) => (firstHeld = resolve));
  await page.route("**/api/progress", async (route) => {
    if (route.request().method() !== "PUT") return route.continue();
    bodies.push(route.request().postDataJSON());
    if (bodies.length === 1) {
      firstHeld();
      await held;
    }
    await route.continue();
  });
  await teleport(page, 125, 11);
  await walkTo(page, 129);
  await firstSeen;

  await walkTo(page, 134);
  await page.keyboard.press("e");
  await expect(page.locator("#toast")).toContainText("fresh checks on every station system");
  expect(bodies).toHaveLength(1);
  release();

  await expect(page.locator("#mission-title")).toHaveText("Station evacuated", { timeout: 10000 });
  expect(bodies[0].openedDoors ?? []).not.toContain("evacuation-door");
  expect(bodies.at(-1).openedDoors).toContain("evacuation-door");
  const saved = await (await page.request.get("/api/progress")).json();
  expect(saved.openedDoors).toContain("evacuation-door");
  expect(saved.rescued).toContain("crew-05");
});
