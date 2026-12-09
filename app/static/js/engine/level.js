// Station Aurora-7 map. One character per 32px tile.
//   #  hull wall           P  player spawn       K  checkpoint
//   ^  electrified floor   w  airlock switch     D  airlock door
//   E  power door          T  diagnostics term.  a/b/c reactor switches
//   1/2 crew to rescue    3-6 later crew (crew-02 .. crew-05)
//   U V Y Z C  chapter 2-6 terminals (see TERMINAL_SYSTEMS)
//   J L M O    chapter 2-5 doors      X  evacuation door   S  shuttle
// Chapters 0-1 keep the original first 63 columns; rooms 2-6 extend east.

import { TILE } from "./physics.js";

export const STATION_MAP = [
  "##################################################################################################################################################",
  "#                     #                           #            #              #              #              #              #              #      #",
  "#                     #                           #            #              #              #              #              #              #      #",
  "#                     #                           #            #              #              #              #              #              #      #",
  "#                     #                           #            #              #              #              #              #              #      #",
  "#                     #                           #            #              #              #              #              #              #      #",
  "#                     #                           #            #              #              #              #              #              #      #",
  "#                     #                           #            #              #              #              #              #              #      #",
  "#                w    #                       ##  #            #              #              #              #              #       ###    #      #",
  "#               ###   D                           E                    ###    J              L              M              O              X      #",
  "#      ##             D                           E                           J              L      ##      M              O              X      #",
  "# P K  ##   ^^^       D K 1   T  ^  a   b   c     E  K   2       K       U    J K 3  ^^  V   L K 4  ##  Y   M K 5  ^^  Z   O K 6      C   X  S   #",
  "##################################################################################################################################################",
  "##################################################################################################################################################",
];

export const REACTOR_SWITCHES = { a: "coolant-pump-a", b: "coolant-pump-b", c: "plasma-valve" };
export const DOOR_IDS = {
  D: "airlock-door",
  E: "power-door",
  J: "docking-door",
  L: "thruster-door",
  M: "navigation-door",
  O: "rescue-door",
  X: "evacuation-door",
};
export const CREW_IDS = { 1: "crew-ines", 2: "crew-malik", 3: "crew-02", 4: "crew-03", 5: "crew-04", 6: "crew-05" };
export const TERMINAL_SYSTEMS = {
  T: "reactor_triage",
  U: "docking_control",
  V: "thruster_controls",
  Y: "navigation_archive",
  Z: "rescue_coordination",
  C: "evacuation_console",
};

export function parseLevel(rows = STATION_MAP) {
  const width = rows[0].length;
  const level = {
    width,
    height: rows.length,
    rows,
    spawn: null,
    checkpoints: [],
    hazards: [],
    doors: {},
    switches: [],
    crew: [],
    terminals: [],
    shuttle: null,
  };
  rows.forEach((row, ty) => {
    if (row.length !== width) throw new Error(`Row ${ty} has length ${row.length}, expected ${width}`);
    [...row].forEach((ch, tx) => {
      const box = { x: tx * TILE, y: ty * TILE, w: TILE, h: TILE, tx, ty };
      if (ch === "P") level.spawn = { x: box.x + 5, y: box.y + 2 };
      else if (ch === "K") level.checkpoints.push({ ...box, id: `cp-${tx}` });
      else if (ch === "^") level.hazards.push({ ...box, y: box.y + 20, h: 12 });
      else if (ch in DOOR_IDS) (level.doors[DOOR_IDS[ch]] ??= []).push(box);
      else if (ch === "w") level.switches.push({ ...box, id: "airlock-switch", kind: "airlock" });
      else if (ch in REACTOR_SWITCHES) level.switches.push({ ...box, id: REACTOR_SWITCHES[ch], kind: "reactor" });
      else if (ch in CREW_IDS) level.crew.push({ ...box, id: CREW_IDS[ch] });
      else if (ch in TERMINAL_SYSTEMS) {
        const system = TERMINAL_SYSTEMS[ch];
        level.terminals.push({ ...box, id: `terminal-${system}`, system });
      } else if (ch === "S") level.shuttle = box;
    });
  });
  if (!level.spawn) throw new Error("Map needs a P spawn tile");
  return level;
}

/** Build a world whose doors are solid until opened. */
export function createWorld(level, openDoors = new Set(), gravityScale = 1) {
  const doorTiles = new Map();
  for (const [id, tiles] of Object.entries(level.doors)) {
    for (const t of tiles) doorTiles.set(`${t.tx},${t.ty}`, id);
  }
  return {
    gravityScale,
    openDoors,
    isSolid(tx, ty) {
      if (tx < 0 || ty < 0 || tx >= level.width || ty >= level.height) return true;
      if (level.rows[ty][tx] === "#") return true;
      const door = doorTiles.get(`${tx},${ty}`);
      return door !== undefined && !openDoors.has(door);
    },
  };
}
