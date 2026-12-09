// Puzzle rules shared by the game and the tests. Pure functions only.

import { overlaps } from "./physics.js";

/**
 * Decide what happens when the player uses a switch.
 * reactorStatus: response of /api/systems/reactor_triage/status (or null).
 * Returns { open: doorId | null, message: i18n key, vars? }.
 */
export function useSwitch(sw, reactorStatus) {
  if (sw.kind === "airlock") return { open: "airlock-door", message: "msg.airlockOpen" };
  if (!reactorStatus || !reactorStatus.online) {
    return { open: null, message: "msg.reactorOffline" };
  }
  if (reactorStatus.details.restore_switch === sw.id) {
    return { open: "power-door", message: "msg.powerRestored", vars: { name: sw.id } };
  }
  return { open: null, message: "msg.wrongSwitch", vars: { name: sw.id } };
}

/** First entity the player box overlaps, or null. */
export function touching(player, entities, pad = 0) {
  const box = { x: player.x - pad, y: player.y - pad, w: player.w + pad * 2, h: player.h + pad * 2 };
  return entities.find((e) => overlaps(box, e)) ?? null;
}

/** Respawn point after touching a hazard: last checkpoint or spawn. */
export function respawnPoint(level, checkpoint) {
  return checkpoint ? { ...checkpoint } : { ...level.spawn };
}
