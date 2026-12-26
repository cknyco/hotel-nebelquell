/** Turns game events into short-lived sprites and lights: chalk dust, muzzle flash, flares, breath, steam, drifting snow. */
import { CHIP, FLAKE, GLINT, GLOW, PUFF } from './particles.js';

const COLD = new Set(['amb_hall', 'amb_wind', 'amb_station', 'amb_kitchen', 'amb_cave', 'amb_chapel', 'amb_tower', 'amb_cellar']);   // rooms where breath shows
const OPEN = { broken_window: 26, belfry_arch: 44 };   // flakes a second that the wind blows in
/** Rows of small candles on the stand in the chapel, src/props_act2_chapel.py: from the wall, below its top, how many. */
const CANDLES = [[0.10, 0.06, 14], [0.24, 0.20, 14], [0.38, 0.34, 13]], FLAME = [1, 0.58, 0.22];
const CHALK = [0.74, 0.76, 0.7], SMOKE = [0.5, 0.5, 0.52], VAPOUR = [0.8, 0.86, 0.9], SNOW = [0.85, 0.9, 1];
const FIRE = [1, 0.72, 0.38], SIGNAL = [1, 0.22, 0.1], BRONZE = [1, 0.6, 0.25];
const FLASH = { pistol: { power: 260, size: 0.16 }, shotgun: { power: 520, size: 0.3 }, flare_gun: { power: 320, size: 0.22 } };
const FLARE_SPEED = 28;

const spread = (s) => (Math.random() - 0.5) * 2 * s;
const mix = (a, b, t) => a.map((v, k) => v + (b[k] - v) * t);

export function createEffects(lighting) {
  let live = [], room = null, calm = false, breathIn = 1, flames = [];

  /** grow: metres per second, drag: share of speed lost per second, gravity: m/s2 */
  const emit = (p) => live.push({ age: 0, life: 1, size: 0.1, grow: 0, alpha: 1, speed: [0, 0, 0], drag: 1, gravity: 0, look: PUFF,
    angle: Math.random() * 6.3, spin: 0, delay: 0, ...p });

  function dust(pos, amount, size = 0.12) {
    for (let i = 0; i < amount; i++) {
      emit({ pos: pos.map((v) => v + spread(0.05)), color: CHALK, size, grow: 0.4, alpha: 0.5, life: 0.8 + Math.random() * 0.9,
        speed: [spread(0.7), spread(0.7), 0.25 + spread(0.4)], drag: 2.6, gravity: 0.25, spin: spread(0.7) });
      for (let k = 0; k < 2; k++) emit({ pos: [...pos], color: CHALK, size: 0.007 + Math.random() * 0.014, look: CHIP, life: 0.9,
        speed: [spread(1.8), spread(1.8), 1 + spread(1.2)], drag: 0.4, gravity: 9.8, spin: spread(14) });
    }
  }

  function sparks(pos, color, amount) {
    for (let i = 0; i < amount; i++) emit({ pos: [...pos], color, look: GLOW, size: 0.02, life: 0.25 + Math.random() * 0.3,
      speed: [spread(3), spread(3), 1.2 + spread(2)], drag: 1, gravity: 9.8 });
  }

  function shot({ weapon, from, to, hit }) {
    const kind = FLASH[weapon];
    if (!kind) return;
    const color = weapon === 'flare_gun' ? SIGNAL : FIRE, dim = calm ? 0.35 : 1;
    const way = to.map((v, k) => v - from[k]), length = Math.hypot(...way) || 1, along = way.map((v) => v / length);
    lighting.add({ pos: from.map((v, k) => v + along[k] * 0.15), color, power: kind.power * dim, life: 0.14 });
    emit({ pos: from, color, look: GLOW, size: kind.size * 1.6, alpha: 0.9 * dim, life: 0.07 });
    emit({ pos: from.map((v, k) => v + along[k] * 0.06), color: [1, 0.93, 0.75], look: GLINT, size: kind.size, alpha: dim, life: 0.05 });
    for (let i = 0; i < 5; i++) emit({ pos: from.map((v, k) => v + along[k] * 0.05 * i), color: SMOKE, size: 0.05, grow: 0.28, alpha: 0.2, life: 1.1 + Math.random() * 0.6,
      speed: along.map((v, k) => v * (1.4 - i * 0.2) + (k === 2 ? 0.15 : spread(0.1))), drag: 3, spin: spread(1) });
    if (hit === 'glocke') sparks(to, BRONZE, 14);
    if (weapon === 'flare_gun') flare(from, to.map((v, k) => v - along[k] * 0.4), length / FLARE_SPEED);
  }

  /** The signal flare flies, then burns where it hit. */
  function flare(from, to, flight) {
    const path = (age) => mix(from, to, Math.min(age / flight, 1));
    lighting.add({ pos: from, path, color: SIGNAL, power: calm ? 90 : 190, life: 5 });
    emit({ pos: from, path, color: SIGNAL, look: GLOW, size: 0.55, alpha: 0.8, life: 4.6 });
    emit({ pos: from, path, color: [1, 0.85, 0.7], look: GLOW, size: 0.14, alpha: 1, life: 4.6 });
    for (let i = 0; i < 46; i++) emit({ pos: to, delay: flight + i * 0.09, color: [0.75, 0.5, 0.46], size: 0.08, grow: 0.32, alpha: 0.2, life: 1.8,
      speed: [spread(0.15), spread(0.15), 0.7], drag: 0.6, spin: spread(0.6) });
  }

  const flake = (pos, speed) => emit({ pos, color: SNOW, look: FLAKE, size: 0.006 + Math.random() * 0.007, alpha: 0.85, life: 4.5, speed, drag: 0.35, gravity: 0.25 });

  /** Something white that rises slowly from a place, or up to `wide` metres beside it, and gets lost. */
  const rise = ([x, y, z], wide, look) => emit({ pos: [x + spread(wide[0]), y + spread(wide[1]), z], color: VAPOUR, drag: 0.15, spin: spread(0.2), ...look });

  /** Mist from the crack in the chapel, steam over the coppers and between the sheets, snow through the hole in the roof. */
  function masks(dt) {
    const often = (perSecond) => Math.random() < dt * perSecond;
    for (const { prop, pos: [x, y, z], size } of room.decor) {
      if (prop === 'floor_crack' && often(9)) rise([x, y, 0.02], [0.6, 0.15], { size: 0.16, grow: 0.16, alpha: 0.26, life: 5.5, speed: [spread(0.11), spread(0.11), 0.14] });
      if (prop === 'skylight' && often(16)) flake([x + spread(size[0] / 2), y + spread(size[1] / 2), z - 0.05], [spread(0.2), spread(0.2), -0.45 + spread(0.15)]);
    }
    for (const { prop, box, h } of room.solids) if (prop === 'wash_copper' && often(5)) {
      rise([(box[0] + box[2]) / 2, (box[1] + box[3]) / 2, h], [0.35, 0.35], { size: 0.2, grow: 0.24, alpha: 0.24, life: 3.4, speed: [spread(0.08), spread(0.08), 0.5] });
    }
    if (room.ambience === 'amb_laundry' && often(4)) {
      rise([room.size[0] / 2, room.size[1] / 2, 0.3 + 1.8 * Math.random()], [room.size[0] / 2, room.size[1] / 2], { size: 0.5, grow: 0.10, alpha: 0.10, life: 7, speed: [spread(0.1), spread(0.1), 0.05] });
    }
  }

  /** Vapour over warm water, snow blown in through a broken window and through the open side of the station. */
  function drift(dt, time) {
    for (const { box, z, drainedWhen } of room.water) if (!drainedWhen.length && Math.random() < dt * 5) {
      emit({ pos: [box[0] + Math.random() * (box[2] - box[0]), box[1] + Math.random() * (box[3] - box[1]), z + 0.05], color: VAPOUR, size: 0.25, grow: 0.12,
        alpha: 0.075, life: 4, speed: [spread(0.05), spread(0.05), 0.16], drag: 0.1, spin: spread(0.2) });
    }
    for (const w of room.decor) if (Math.random() < dt * (OPEN[w.prop] ?? 0)) {
      const along = spread(w.size[0] * 0.4), c = Math.cos(w.yaw), s = Math.sin(w.yaw), gust = 0.7 + 0.5 * Math.sin(time * 0.7);
      flake([w.pos[0] - s * along + c * 0.15, w.pos[1] + c * along + s * 0.15, w.pos[2] + w.size[2] * (0.35 + 0.55 * Math.random())],
        [c * gust + spread(0.3), s * gust + spread(0.3), -0.35 + spread(0.15)]);
    }
    if (room.ambience === 'amb_station' && Math.random() < dt * 40) {
      const [w, d, h] = room.size;
      flake([Math.random() * w, d - 0.3 - Math.random() * 2.5, h * (0.5 + 0.5 * Math.random())], [0.5 + spread(0.4), -0.5 + spread(0.4), -0.5 + spread(0.2)]);
    }
  }

  return {
    enter(next, reduced) {
      room = next;
      calm = reduced;
      live = [];
      flames = room.solids.filter((s) => s.prop === 'candle_stand').flatMap(({ box, h }) => CANDLES.flatMap(([out, down, many]) => Array.from({ length: many }, (_, i) =>
        [box[0] + out, box[1] + 0.1 + (box[3] - box[1] - 0.2) * i / (many - 1), h - down + 0.115])));
    },

    handle(event) {
      if (event.type === 'shot') shot(event);
      if (event.type === 'enemy_hit') dust(event.pos, event.damage > 50 ? 9 : 5);
    },

    /** A body fell, or crust cracks as one gets up. */
    slump: (pos) => dust(pos, 7, 0.16),

    /** mouths: [{pos, forward, effort}] of everyone who breathes */
    update(dt, time, mouths) {
      drift(dt, time);
      masks(dt);
      breathIn -= dt * (mouths[0]?.effort ?? 1);
      if (breathIn < 0) {
        breathIn = 3.4;
        if (COLD.has(room.ambience)) for (const { pos, forward } of mouths) for (let i = 0; i < 4; i++) {
          emit({ pos: pos.map((v, k) => v + forward[k] * 0.02 * i), delay: i * 0.11, color: VAPOUR, size: 0.025, grow: 0.11, alpha: 0.13, life: 1.5,
            speed: forward.map((v, k) => v * 0.42 + (k === 2 ? 0.05 : spread(0.03))), drag: 1.7, spin: spread(0.5) });
        }
      }
      for (const p of live) {
        if ((p.delay -= dt) > 0) continue;
        p.age += dt;
        p.size += p.grow * dt;
        p.angle += p.spin * dt;
        p.pos = p.path ? p.path(p.age) : p.pos.map((v, k) => v + p.speed[k] * dt);
        const keep = Math.exp(-p.drag * dt);
        p.speed = [p.speed[0] * keep, p.speed[1] * keep, p.speed[2] * keep - p.gravity * dt];
        if (p.pos[2] < p.size && p.gravity && !p.path) { p.pos[2] = p.size; p.speed = [0, 0, 0]; }
      }
      live = live.filter((p) => p.age < p.life);
    },

    /** Everything to draw now. Glints mark things to pick up; those he needs (`main`) shine golden, larger and without a pause, a black
     *  slip (`slip`) the same in silver. */
    sprites(time, glints) {
      const shown = live.filter((p) => p.delay <= 0).map((p) => ({ ...p, alpha: p.alpha * (1 - p.age / p.life) * Math.min(1, p.age / 0.06 + (p.look >= GLOW ? 1 : 0)) }));
      flames.forEach((pos, i) => shown.push({ pos, color: FLAME, look: GLOW, size: 0.055, angle: 0, alpha: calm ? 0.4 : 0.38 + 0.14 * Math.sin(time * 9 + i * 2.4) * Math.sin(time * 2.3 + i) }));
      for (const { pos: [x, y, z], main, slip } of glints) {
        const beat = Math.max(0, Math.sin(time * 2.1 + x * 3 + y * 5)) ** (main || slip ? 2 : 10);
        const look = main || slip ? { size: 0.42 + 0.2 * beat, color: slip ? [0.78, 0.9, 1] : [1, 0.82, 0.4], alpha: 0.85 + 0.15 * beat } : { size: 0.05 + 0.13 * beat, color: [0.9, 0.95, 1], alpha: 0.25 + 0.7 * beat };
        shown.push({ pos: [x, y, z + 0.1], ...look, look: GLINT, angle: 0 });
      }
      return shown;
    },
  };
}
