// Pure, deterministic platformer physics. No DOM access: tested with `node --test`.

export const TILE = 32;

export const PHYSICS = {
  gravity: 1800,
  moveSpeed: 220,
  accel: 2400,
  friction: 2600,
  jumpSpeed: 640,
  jumpCut: 0.45,
  maxFall: 900,
  coyoteTime: 0.1,
  jumpBuffer: 0.12,
};

export function createBody(x, y, w = 22, h = 30) {
  return { x, y, w, h, vx: 0, vy: 0, onGround: false, coyote: 0, buffer: 0 };
}

function approach(value, target, delta) {
  if (value < target) return Math.min(value + delta, target);
  return Math.max(value - delta, target);
}

function overlapsSolid(body, world) {
  const x0 = Math.floor(body.x / TILE);
  const x1 = Math.floor((body.x + body.w - 0.001) / TILE);
  const y0 = Math.floor(body.y / TILE);
  const y1 = Math.floor((body.y + body.h - 0.001) / TILE);
  for (let ty = y0; ty <= y1; ty++) {
    for (let tx = x0; tx <= x1; tx++) {
      if (world.isSolid(tx, ty)) return { tx, ty };
    }
  }
  return null;
}

function moveX(body, world, dx) {
  body.x += dx;
  const hit = overlapsSolid(body, world);
  if (!hit) return;
  if (dx > 0) body.x = hit.tx * TILE - body.w;
  else if (dx < 0) body.x = (hit.tx + 1) * TILE;
  body.vx = 0;
}

function moveY(body, world, dy) {
  body.y += dy;
  const hit = overlapsSolid(body, world);
  if (!hit) return false;
  if (dy > 0) {
    body.y = hit.ty * TILE - body.h;
    body.vy = 0;
    return true;
  }
  body.y = (hit.ty + 1) * TILE;
  body.vy = 0;
  return false;
}

/**
 * Advance one fixed timestep.
 * input: { left, right, jumpPressed, jumpHeld }
 * world: { isSolid(tx, ty), gravityScale? }
 */
export function stepBody(body, input, world, dt, params = PHYSICS) {
  const dir = (input.right ? 1 : 0) - (input.left ? 1 : 0);
  const rate = dir !== 0 ? params.accel : params.friction;
  body.vx = approach(body.vx, dir * params.moveSpeed, rate * dt);

  body.coyote = body.onGround ? params.coyoteTime : Math.max(0, body.coyote - dt);
  body.buffer = input.jumpPressed ? params.jumpBuffer : Math.max(0, body.buffer - dt);

  if (body.buffer > 0 && (body.onGround || body.coyote > 0)) {
    body.vy = -params.jumpSpeed;
    body.buffer = 0;
    body.coyote = 0;
    body.onGround = false;
  }
  if (!input.jumpHeld && body.vy < 0) body.vy *= 1 - params.jumpCut * dt * 10;

  const gravity = params.gravity * (world.gravityScale ?? 1);
  body.vy = Math.min(body.vy + gravity * dt, params.maxFall);

  moveX(body, world, body.vx * dt);
  body.onGround = moveY(body, world, body.vy * dt);
  return body;
}

export function overlaps(a, b) {
  return a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;
}

/** Fixed-timestep accumulator with bounded catch-up. Returns steps to run. */
export function consumeSteps(state, elapsed, dt = 1 / 60, maxSteps = 5) {
  state.acc = Math.min(state.acc + elapsed, dt * maxSteps);
  let steps = 0;
  while (state.acc >= dt) {
    state.acc -= dt;
    steps++;
  }
  return steps;
}
