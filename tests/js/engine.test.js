import { test } from "node:test";
import assert from "node:assert/strict";

import { TILE, PHYSICS, createBody, stepBody, consumeSteps } from "../../app/static/js/engine/physics.js";
import { parseLevel, createWorld, STATION_MAP } from "../../app/static/js/engine/level.js";
import { overlaps } from "../../app/static/js/engine/physics.js";
import {
  useSwitch,
  respawnPoint,
  activeMission,
  canOpenDoor,
  finalReadiness,
  acknowledges,
} from "../../app/static/js/engine/rules.js";

// Mirrors missions/manifest.json (ordered objectives used by the game).
const MISSIONS = [
  { id: 0, system: null, doors: ["airlock-door"], crew: "crew-ines", completion: "rescue" },
  { id: 1, system: "reactor_triage", doors: ["power-door"], crew: "crew-malik", completion: "rescue" },
  { id: 2, system: "docking_control", doors: ["docking-door"], crew: "crew-02", completion: "rescue" },
  { id: 3, system: "thruster_controls", doors: ["thruster-door"], crew: "crew-03", completion: "rescue" },
  { id: 4, system: "navigation_archive", doors: ["navigation-door"], crew: "crew-04", completion: "rescue" },
  { id: 5, system: "rescue_coordination", doors: ["rescue-door"], crew: "crew-05", completion: "rescue" },
  { id: 6, system: "evacuation_console", doors: ["evacuation-door"], crew: null, completion: "evacuation" },
];
const ALL_CREW = ["crew-ines", "crew-malik", "crew-02", "crew-03", "crew-04", "crew-05"];
const ALL_SYSTEMS = MISSIONS.filter((m) => m.system).map((m) => m.system);
const allOnline = Object.fromEntries(ALL_SYSTEMS.map((s) => [s, { online: true }]));

// The original two-chapter map; its first 63 columns must not change.
const ORIGINAL_MAP = [
  "################################################################",
  ...Array(7).fill("#                     #                           #            #"),
  "#                w    #                       ##  #            #",
  "#               ###   D                           E            #",
  "#      ##             D                           E            #",
  "# P K  ##   ^^^       D K 1   T  ^  a   b   c     E  K   2     #",
  "################################################################",
  "################################################################",
];

const DT = 1 / 60;
const idle = { left: false, right: false, jumpPressed: false, jumpHeld: false };
const floorWorld = { isSolid: (tx, ty) => ty >= 10 };

function settle(body, world, frames = 60) {
  for (let i = 0; i < frames; i++) stepBody(body, idle, world, DT);
}

test("body falls and lands on the floor", () => {
  const body = createBody(64, 100);
  settle(body, floorWorld, 120);
  assert.equal(body.onGround, true);
  assert.equal(body.y + body.h, 10 * TILE);
  assert.equal(body.vy, 0);
});

test("jump rises then lands back at the same height", () => {
  const body = createBody(64, 100);
  settle(body, floorWorld, 120);
  const groundY = body.y;
  stepBody(body, { ...idle, jumpPressed: true, jumpHeld: true }, floorWorld, DT);
  let peak = body.y;
  for (let i = 0; i < 120; i++) {
    stepBody(body, { ...idle, jumpHeld: true }, floorWorld, DT);
    peak = Math.min(peak, body.y);
  }
  assert.ok(groundY - peak > 2 * TILE, "full jump clears two tiles");
  assert.equal(body.y, groundY);
});

test("releasing jump early gives a lower jump", () => {
  const heights = [true, false].map((held) => {
    const body = createBody(64, 100);
    settle(body, floorWorld, 120);
    const start = body.y;
    stepBody(body, { ...idle, jumpPressed: true, jumpHeld: true }, floorWorld, DT);
    let peak = body.y;
    for (let i = 0; i < 90; i++) {
      stepBody(body, { ...idle, jumpHeld: held }, floorWorld, DT);
      peak = Math.min(peak, body.y);
    }
    return start - peak;
  });
  assert.ok(heights[0] > heights[1]);
});

test("coyote time allows a jump just after walking off a ledge", () => {
  const ledge = { isSolid: (tx, ty) => ty >= 10 && tx <= 2 };
  const body = createBody(2 * TILE + 8, 100);
  settle(body, ledge, 120);
  // Walk right until no longer supported.
  let frames = 0;
  while (body.onGround && frames++ < 60) stepBody(body, { ...idle, right: true }, ledge, DT);
  assert.equal(body.onGround, false);
  stepBody(body, { ...idle, right: true, jumpPressed: true, jumpHeld: true }, ledge, DT);
  assert.ok(body.vy < 0, "jump still allowed during coyote time");
});

test("walls stop horizontal movement", () => {
  const walled = { isSolid: (tx, ty) => ty >= 10 || tx >= 5 };
  const body = createBody(64, 100);
  for (let i = 0; i < 180; i++) stepBody(body, { ...idle, right: true }, walled, DT);
  assert.equal(body.x + body.w, 5 * TILE);
  assert.equal(body.vx, 0);
});

test("lower gravity scale gives a higher jump", () => {
  const peakFor = (gravityScale) => {
    const world = { ...floorWorld, gravityScale };
    const body = createBody(64, 100);
    settle(body, world, 240);
    const start = body.y;
    stepBody(body, { ...idle, jumpPressed: true, jumpHeld: true }, world, DT);
    let peak = body.y;
    for (let i = 0; i < 240; i++) {
      stepBody(body, { ...idle, jumpHeld: true }, world, DT);
      peak = Math.min(peak, body.y);
    }
    return start - peak;
  };
  assert.ok(peakFor(0.5) > peakFor(1));
});

test("fixed timestep caps catch-up after a long pause", () => {
  const clock = { acc: 0 };
  assert.equal(consumeSteps(clock, 10, DT, 5), 5);
  assert.equal(consumeSteps({ acc: 0 }, DT * 2.5, DT, 5), 2);
});

test("station map parses with spawn, doors, switches, crew and terminals", () => {
  const level = parseLevel();
  assert.equal(level.rows.length, STATION_MAP.length);
  assert.ok(level.spawn);
  for (const tiles of Object.values(level.doors)) assert.equal(tiles.length, 3);
  assert.deepEqual(Object.keys(level.doors).sort(), MISSIONS.flatMap((m) => m.doors).sort());
  assert.deepEqual(level.switches.map((s) => s.id).sort(), ["airlock-switch", "coolant-pump-a", "coolant-pump-b", "plasma-valve"]);
  assert.deepEqual(level.crew.map((c) => c.id).sort(), [...ALL_CREW].sort());
  assert.deepEqual(level.terminals.map((t) => t.system).sort(), [...ALL_SYSTEMS].sort());
  assert.ok(level.shuttle);
});

test("all rows share one width and chapters 0-1 keep their original layout except the easier tutorial sparks", () => {
  const width = STATION_MAP[0].length;
  assert.ok(width > ORIGINAL_MAP[0].length, "map extends east");
  for (const [ty, row] of STATION_MAP.entries()) {
    assert.equal(row.length, width);
    const expectedRow = ty === 11 ? ORIGINAL_MAP[ty].replace("^^^", " ^ ") : ORIGINAL_MAP[ty];
    assert.equal(row.slice(0, 63), expectedRow.slice(0, 63), `row ${ty}`);
  }
  const level = parseLevel();
  assert.equal(level.doors["airlock-door"][0].tx, 22);
  assert.equal(level.doors["power-door"][0].tx, 50);
  assert.equal(level.terminals.find((t) => t.system === "reactor_triage").tx, 30);
  assert.deepEqual(level.crew.slice(0, 2).map((c) => [c.id, c.tx]), [["crew-ines", 26], ["crew-malik", 57]]);
});

test("each chapter has at most two spark tiles", () => {
  const level = parseLevel();
  let left = 0;
  MISSIONS.forEach((mission, index) => {
    const right = index === MISSIONS.length - 1 ? level.width : level.doors[mission.doors[0]][0].tx;
    const count = level.hazards.filter(({ tx }) => tx >= left && tx < right).length;
    assert.ok(count <= 2, `chapter ${mission.id} has ${count} spark tiles`);
    left = right;
  });
});

test("a brief jump clears the tutorial spark tile from several approach distances", () => {
  const level = parseLevel();
  const world = createWorld(level);
  const spark = level.hazards.find((hazard) => hazard.tx < level.doors["airlock-door"][0].tx);
  const sparkEnd = spark.x + spark.w;

  for (const distance of [16, 32, 48, 64]) {
    const body = createBody(0, 0);
    body.x = spark.x - distance - body.w;
    body.y = (spark.ty + 1) * TILE - body.h;
    body.onGround = true;
    body.vx = PHYSICS.moveSpeed;
    let landed = false;

    for (let frame = 0; frame < 100; frame++) {
      stepBody(body, { ...idle, right: true, jumpPressed: frame === 0, jumpHeld: frame < 6 }, world, DT);
      assert.equal(level.hazards.some((hazard) => overlaps(body, hazard)), false, `distance ${distance}`);
      if (frame > 0 && body.onGround) {
        landed = true;
        break;
      }
    }

    assert.equal(landed, true, `distance ${distance}: jump lands`);
    assert.ok(body.x >= sparkEnd, `distance ${distance}: landed beyond the spark`);
  }
});

test("each later room sits east of the previous door in chapter order", () => {
  const level = parseLevel();
  const doorX = (id) => level.doors[id][0].tx;
  const crewX = (id) => level.crew.find((c) => c.id === id).tx;
  const termX = (system) => level.terminals.find((t) => t.system === system).tx;
  for (const m of MISSIONS.slice(2)) {
    const door = m.doors[0];
    assert.ok(termX(m.system) < doorX(door), `${m.system} terminal before ${door}`);
    if (m.crew) assert.ok(crewX(m.crew) > doorX(door), `${m.crew} behind ${door}`);
    const checkpoint = level.checkpoints.find((c) => c.tx < termX(m.system) && c.tx > termX(m.system) - 15);
    assert.ok(checkpoint, `checkpoint in ${m.system} room`);
  }
  assert.ok(level.shuttle.tx > doorX("evacuation-door"));
});

test("new corridors are reachable once doors open and sealed while closed", () => {
  const level = parseLevel();
  const hazardAhead = (body) =>
    level.hazards.some((h) => h.x > body.x && h.x - (body.x + body.w) < 1.5 * TILE) ||
    [1, 2].some((d) => level.rows[11][Math.floor((body.x + body.w) / TILE) + d] === "#");
  const run = (openDoors, frames = 1800) => {
    const world = createWorld(level, new Set(openDoors));
    const body = createBody(53 * TILE + 5, 11 * TILE + 2);
    let touchedHazard = false;
    for (let i = 0; i < frames; i++) {
      const jump = body.onGround && hazardAhead(body);
      stepBody(body, { left: false, right: true, jumpPressed: jump, jumpHeld: true }, world, DT);
      if (level.hazards.some((h) => overlaps(body, h))) touchedHazard = true;
    }
    return { x: body.x, touchedHazard };
  };
  const everyDoor = Object.keys(level.doors);
  const open = run(everyDoor);
  assert.ok(open.x >= level.shuttle.x - TILE, `reached x=${open.x}`);
  assert.equal(open.touchedHazard, false);
  for (const door of ["docking-door", "thruster-door", "navigation-door", "rescue-door", "evacuation-door"]) {
    const blocked = run(everyDoor.filter((d) => d !== door));
    assert.ok(blocked.x + 22 <= level.doors[door][0].x, `${door} blocks the corridor`);
  }
});

test("map rejects ragged rows", () => {
  assert.throws(() => parseLevel(["#P#", "##"]), /length/);
});

test("closed doors are solid and open doors are passable", () => {
  const level = parseLevel();
  const door = level.doors["airlock-door"][0];
  assert.equal(createWorld(level).isSolid(door.tx, door.ty), true);
  assert.equal(createWorld(level, new Set(["airlock-door"])).isSolid(door.tx, door.ty), false);
});

test("player cannot walk through the closed airlock door", () => {
  const level = parseLevel();
  const door = level.doors["airlock-door"][0];
  const body = createBody(door.x - 3 * TILE, 11 * TILE + 2);
  const world = createWorld(level);
  for (let i = 0; i < 240; i++) stepBody(body, { ...idle, right: true }, world, DT);
  assert.ok(body.x + body.w <= door.x);
});

test("reactor switches only open the power door with online diagnostics naming them", () => {
  const sw = { kind: "reactor", id: "coolant-pump-b" };
  assert.equal(useSwitch(sw, null).open, null);
  assert.equal(useSwitch(sw, { online: false }).message, "msg.reactorOffline");
  const online = { online: true, details: { restore_switch: "coolant-pump-b" } };
  assert.equal(useSwitch(sw, online).open, "power-door");
  assert.equal(useSwitch({ kind: "reactor", id: "plasma-valve" }, online).message, "msg.wrongSwitch");
  assert.equal(useSwitch({ kind: "airlock", id: "airlock-switch" }, null).open, "airlock-door");
  assert.equal(useSwitch({ kind: "mystery", id: "coolant-pump-b" }, online).open, null);
});

test("active mission follows ordered objectives; old two-rescue saves reach chapter 2", () => {
  assert.equal(activeMission(MISSIONS, new Set(), new Set()).id, 0);
  assert.equal(activeMission(MISSIONS, new Set(["crew-ines", "crew-malik"]), new Set(["airlock-door", "power-door"])).id, 2);
  assert.equal(activeMission(MISSIONS, new Set(ALL_CREW), new Set()).id, 6);
  assert.equal(activeMission(MISSIONS, new Set(ALL_CREW), new Set(["evacuation-door"])), null);
});

test("later doors need the previous mission complete and their own system online", () => {
  const two = new Set(["crew-ines", "crew-malik"]);
  const docking = { docking_control: { online: true } };
  assert.equal(canOpenDoor("docking-door", MISSIONS, two, new Set(), docking).open, true);
  assert.equal(canOpenDoor("docking-door", MISSIONS, two, new Set(), { docking_control: { online: false } }).message, "msg.systemOffline");
  assert.equal(canOpenDoor("docking-door", MISSIONS, two, new Set(), {}).open, false);
  const early = canOpenDoor("docking-door", MISSIONS, new Set(["crew-ines"]), new Set(), docking);
  assert.deepEqual([early.open, early.message, early.vars.mission], [false, "msg.doorPrereq", 1]);
});

test("out-of-order and unknown doors never open, even with every system online", () => {
  const two = new Set(["crew-ines", "crew-malik"]);
  assert.equal(canOpenDoor("navigation-door", MISSIONS, two, new Set(), allOnline).open, false);
  assert.equal(canOpenDoor("rescue-door", MISSIONS, two, new Set(), allOnline).vars.mission, 2);
  assert.equal(canOpenDoor("evacuation-door", MISSIONS, two, new Set(), allOnline).open, false);
  assert.equal(canOpenDoor("vault-door", MISSIONS, new Set(ALL_CREW), new Set(), allOnline).message, "msg.unknownDevice");
  assert.equal(canOpenDoor("airlock-door", MISSIONS, new Set(), new Set(), allOnline).open, false);
});

test("final exit needs all six rescues and all six systems online", () => {
  assert.deepEqual(finalReadiness(MISSIONS, new Set(ALL_CREW), allOnline), { ready: true, blockers: [] });
  const partial = finalReadiness(MISSIONS, new Set(ALL_CREW.slice(0, 5)), { ...allOnline, evacuation_console: { online: false } });
  assert.deepEqual(partial.blockers, ["crew:crew-05", "system:evacuation_console"]);
  assert.equal(finalReadiness(MISSIONS, new Set(ALL_CREW), {}).blockers.length, 6);
  const final = canOpenDoor("evacuation-door", MISSIONS, new Set(ALL_CREW), new Set(), { ...allOnline, navigation_archive: { online: false } });
  assert.deepEqual([final.open, final.vars.blockers], [false, "system:navigation_archive"]);
  assert.equal(canOpenDoor("evacuation-door", MISSIONS, new Set(ALL_CREW), new Set(), allOnline).open, true);
});

test("completion counts only when the saved progress acknowledges every fact", () => {
  const doors = ["airlock-door", "evacuation-door"];
  assert.equal(acknowledges({ rescued: ALL_CREW, openedDoors: doors }, ALL_CREW, doors), true);
  assert.equal(acknowledges({ rescued: ALL_CREW, openedDoors: ["airlock-door"] }, ALL_CREW, doors), false);
  assert.equal(acknowledges({ rescued: ALL_CREW.slice(1), openedDoors: doors }, ALL_CREW, doors), false);
  assert.equal(acknowledges(null, ALL_CREW, doors), false);
});

test("respawn uses last checkpoint, else spawn", () => {
  const level = parseLevel();
  assert.deepEqual(respawnPoint(level, null), level.spawn);
  assert.deepEqual(respawnPoint(level, { x: 1, y: 2 }), { x: 1, y: 2 });
});
