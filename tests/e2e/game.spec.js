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

test("tutorial: airlock switch opens the door and Inès is rescued", async ({ page }) => {
  await openGame(page);
  await expect(page.locator("#mission-title")).toHaveText("Tutorial · Airlock");
  expect(await doorOpen(page, "airlock-door")).toBe(false);

  await teleport(page, 17, 8);
  await page.keyboard.press("e");
  await expect.poll(() => doorOpen(page, "airlock-door")).toBe(true);

  await teleport(page, 20, 11);
  await page.keyboard.down("ArrowRight");
  await expect(page.locator("#rescued-count")).toHaveText("1 / 6", { timeout: 5000 });
  await page.keyboard.up("ArrowRight");
  await expect(page.locator("#mission-title")).toHaveText("Chapter 1 · Reactor diagnostics");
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

test("chapter 1: repaired diagnostics name the switch that opens the power door", async ({ page }) => {
  await openGame(page);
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
  await openGame(page);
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
});
