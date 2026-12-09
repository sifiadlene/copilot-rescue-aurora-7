import { test } from "node:test";
import assert from "node:assert/strict";

import { TILE, createBody, stepBody, consumeSteps } from "../../app/static/js/engine/physics.js";
import { parseLevel, createWorld, STATION_MAP } from "../../app/static/js/engine/level.js";
import { useSwitch, respawnPoint } from "../../app/static/js/engine/rules.js";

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

test("station map parses with spawn, doors, switches and crew", () => {
  const level = parseLevel();
  assert.equal(level.rows.length, STATION_MAP.length);
  assert.ok(level.spawn);
  assert.equal(level.doors["airlock-door"].length, 3);
  assert.equal(level.doors["power-door"].length, 3);
  assert.deepEqual(level.switches.map((s) => s.id).sort(), ["airlock-switch", "coolant-pump-a", "coolant-pump-b", "plasma-valve"]);
  assert.equal(level.crew.length, 2);
  assert.ok(level.terminal);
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
});

test("respawn uses last checkpoint, else spawn", () => {
  const level = parseLevel();
  assert.deepEqual(respawnPoint(level, null), level.spawn);
  assert.deepEqual(respawnPoint(level, { x: 1, y: 2 }), { x: 1, y: 2 });
});
