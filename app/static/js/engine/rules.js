// Puzzle rules shared by the game and the tests. Pure functions only.

import { overlaps } from "./physics.js";

/**
 * Decide what happens when the player uses a switch.
 * reactorStatus: response of /api/systems/reactor_triage/status (or null).
 * Returns { open: doorId | null, message: i18n key, vars? }.
 */
export function useSwitch(sw, reactorStatus) {
  if (sw.kind === "airlock") return { open: "airlock-door", message: "msg.airlockOpen" };
  if (sw.kind !== "reactor") return { open: null, message: "msg.unknownDevice" };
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

// ---------- chapter progression ----------
// `missions` is the ordered list from /api/missions. `rescued` and `openedDoors`
// are Sets of saved identifiers. `statuses` maps system ID -> status response.

export function orderedMissions(missions) {
  return [...missions].sort((a, b) => a.id - b.id);
}

export function missionComplete(mission, rescued, openedDoors) {
  if (mission.completion === "evacuation") return mission.doors.every((d) => openedDoors.has(d));
  return mission.crew ? rescued.has(mission.crew) : false;
}

/** First mission whose objective is not met yet, or null when the station is evacuated. */
export function activeMission(missions, rescued, openedDoors) {
  return orderedMissions(missions).find((m) => !missionComplete(m, rescued, openedDoors)) ?? null;
}

export function missionForDoor(missions, doorId) {
  return missions.find((m) => Array.isArray(m.doors) && m.doors.includes(doorId)) ?? null;
}

const isOnline = (statuses, system) => statuses?.[system]?.online === true;

/**
 * Everything the final exit needs: every crew member named by a mission is
 * rescued and every mission system reported online in `statuses`.
 * Returns { ready, blockers } with sorted `crew:<id>` / `system:<id>` entries.
 */
export function finalReadiness(missions, rescued, statuses) {
  const blockers = [];
  for (const m of missions) {
    if (m.crew && !rescued.has(m.crew)) blockers.push(`crew:${m.crew}`);
    if (m.system && !isOnline(statuses, m.system)) blockers.push(`system:${m.system}`);
  }
  blockers.sort();
  return { ready: blockers.length === 0, blockers };
}

/**
 * Decide whether a terminal-controlled door may open.
 * Returns { open: boolean, message: i18n key, vars? }.
 * Unknown doors, doors without a system and out-of-order attempts never open.
 */
export function canOpenDoor(doorId, missions, rescued, openedDoors, statuses) {
  const mission = missionForDoor(missions, doorId);
  if (!mission || !mission.system) return { open: false, message: "msg.unknownDevice" };
  const earlier = orderedMissions(missions).filter((m) => m.id < mission.id);
  const pending = earlier.find((m) => !missionComplete(m, rescued, openedDoors));
  if (pending) return { open: false, message: "msg.doorPrereq", vars: { mission: pending.id } };
  if (mission.completion === "evacuation") {
    const { ready, blockers } = finalReadiness(missions, rescued, statuses);
    return ready
      ? { open: true, message: "msg.evacSaving" }
      : { open: false, message: "msg.evacBlocked", vars: { blockers: blockers.join(", ") } };
  }
  if (!isOnline(statuses, mission.system)) {
    return { open: false, message: "msg.systemOffline", vars: { system: mission.system } };
  }
  return { open: true, message: "msg.systemOnline", vars: { system: mission.system } };
}

/** True when a saved progress response contains every expected fact. */
export function acknowledges(progress, rescued, openedDoors) {
  if (!progress || !Array.isArray(progress.rescued) || !Array.isArray(progress.openedDoors)) return false;
  return rescued.every((id) => progress.rescued.includes(id)) && openedDoors.every((id) => progress.openedDoors.includes(id));
}
