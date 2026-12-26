/** A player for the tests. He reads the state like a person reads the screen, and acts only through the input of step(). */
import { secondsLeft, TEAS } from '../web/js/sim/brewing.js';
import { thingsIn } from '../web/js/sim/building.js';
import { marksOf, namesLeft, slipsIn, struckOut } from '../web/js/sim/evidence.js';
import { bearing, clamp, distance, sees, settle, slide, wrap } from '../web/js/sim/geometry.js';
import { countOf, slotOf } from '../web/js/sim/inventory.js';
import { nextPoint, pathLength } from '../web/js/sim/nav.js';
import { chance, random } from '../web/js/sim/rng.js';
import { DOOR_REACH, ITEM_REACH, STEP } from '../web/js/sim/types.js';
import { IDLE, types, world } from './driver.js';
import { nextTask, nextTea } from './plan.js';

/**
 * reaction: seconds before he acts on a threat. mash: presses per second when held. slack: extra seconds between shots.
 * care: how much of the safe distance he keeps, and how early he heals.
 */
export const SKILL = {
  steady: { reaction: 0.25, mash: 9, slack: 0.1, care: 1 },
  average: { reaction: 0.5, mash: 6, slack: 0.35, care: 0.7 },
  clumsy: { reaction: 1, mash: 3, slack: 0.8, care: 0.35 },
};
const strength = type => TEAS[type]?.heal ?? world.items[type].heal ?? 0;
const RADIUS = world.player.radius;
const FIGHT = 6.5;              // metres at which he deals with a Steeped
const PATIENCE = 30;            // seconds he tries to do one thing without taking a risk
const UPRIGHT = ['idle', 'chase', 'lunge', 'hit', 'rise'];

/** Is Herr Glocke here and on his feet, and after him? */
const hunted = ({ stalker, room, flags }) => stalker.phase !== 'absent' && stalker.room === room && stalker.state !== 'stunned' && !flags.case_solved;

/**
 * ending: which of the six he wants. solve: he finds out who it was; for "peace" and "midnight" he has to. wrong: so often he accuses
 * somebody else first. tour: he does everything there is to do upstairs. early: all that before he goes down to Christoph.
 */
export class Bot {
  constructor(seed, { ending = 'ring', skill = 'average', solve = ['peace', 'midnight'].includes(ending), wrong = 0, tour = false, early = false } = {}) {
    this.dice = { rngState: (seed * 7919 + 13) >>> 0 };
    this.goal = { ending, solve, tour, early };
    this.wrong = wrong;
    this.skill = SKILL[skill];
    this.reborn({ flags: {} });
  }

  /** After loading a save he starts thinking afresh. */
  reborn({ flags }) {
    Object.assign(this, { alarm: 0, trigger: 0, orders: [], doing: '', rethink: 0, stand: null, since: 0 });
    this.saved = { ...flags };
  }

  think(state) {
    this.input = { ...IDLE };
    this.trigger = Math.max(0, this.trigger - STEP);
    this[state.mode]?.(state);
    return this.input;
  }

  // ------------------------------------------------------------------------------------------- menus and dialogue

  ui(cmd, more = {}) {
    this.input.ui = { cmd, ...more };
  }

  dialogue() {
    this.ui('next');
  }

  note() {
    this.ui('close');
  }

  puzzle(state) {
    const { kind, solution } = world.puzzles[state.puzzle], { values } = state.puzzles[state.puzzle];
    if (kind === 'bells') return this.ui('strike', { index: solution[values.length] });
    const wrong = values.findIndex((v, i) => v !== solution[i]);
    if (wrong < 0) this.ui('confirm');
    else this.ui('set', { index: wrong, value: values[wrong] + Math.sign(solution[wrong] - values[wrong]) });
  }

  inventory() {
    const order = this.orders.shift();
    this.input.ui = order ?? { cmd: 'close' };
  }

  /** The knife goes into the trunk as soon as there is something better. */
  storage(state) {
    const slot = state.inventory.findIndex(s => s?.type === 'knife');
    if (slot >= 0) this.ui('store', { slot });
    else this.ui('close');
  }

  stove(state) {
    const tea = nextTea(state);
    if (tea) this.ui('brew', { herbs: TEAS[tea].needs });
    else this.ui('close');
  }

  /** On Normal and Hard the names are his to strike: he strikes every name that a slip he has read rules out, and nothing else. */
  notebook(state) {
    const next = this.toStrike(state);
    if (next) this.ui('mark', next);
    else this.ui('close');
  }
  toStrike(state) {
    if (!state.case) return null;
    const out = struckOut(world, state), marks = marksOf(world, state);
    for (const column of Object.keys(out)) {
      if (state.case.lit.includes(column)) continue;
      const option = Object.keys(out[column]).find(id => !marks[column].includes(id));
      if (option) return { column, option };
    }
    return null;
  }

  /** The names that glow in the notebook; as long as he wants to be wrong, for every ring that is not lit one that is not it. */
  accuse(state) {
    const { rings, lit, wrong } = state.case, open = namesLeft(world, state);
    for (const { id: column, options } of world.case.columns) {
      if (lit.includes(column)) continue;
      const others = options.map(({ id }) => id).filter(id => !open[column].includes(id));
      const option = wrong < this.wrong && (column !== 'who' || wrong === 0) ? others[wrong % others.length] : open[column][0];
      if (rings[column] !== option) return this.ui('turn', { column, option });
    }
    this.ui('accuse');
  }

  sign() {
    this.ui('yes');
  }

  /** Opens the inventory and gives one command there. */
  order(cmd, more) {
    this.orders = [{ cmd, ...more }];
    this.ui('inventory');
  }

  // ----------------------------------------------------------------------------------------------------- the world

  play(state) {
    const { player } = state;
    if (player.heldBy) {
      this.doing = 'struggling';
      this.input.use = chance(this.dice, this.skill.mash * STEP);
      return;
    }
    if (this.needsHealing(state)) return;
    const foe = this.nearestFoe(state);
    this.alarm = foe ? this.alarm + STEP : 0;
    if (foe && this.alarm > this.skill.reaction && this.fight(state, foe)) return;
    if (!foe && player.busy === 0 && !hunted(state) && this.tidy(state)) return;
    if (!foe && player.busy === 0 && !hunted(state) && this.toStrike(state)) return this.ui('notebook');        // he had shut it too early
    this.carryOn(state);
  }

  /** The strongest thing that is not wasted on him; food also for small wounds, and near death whatever helps most. */
  needsHealing(state) {
    const { player, inventory } = state, missing = world.player.hp - player.hp;
    const stock = inventory.map((s, slot) => ({ slot, food: types.FOOD.includes(s?.type), heal: s ? strength(s.type) : 0 }))
      .filter(s => s.heal > 0).sort((a, b) => a.heal - b.heal);
    const fitting = stock.filter(s => s.heal <= missing);
    let choice = fitting.find(s => s.food);
    if (missing >= 80 - 30 * this.skill.care) choice = fitting.at(-1) ?? stock[0];
    if (player.hp <= 25) choice = stock.at(-1);
    choice ??= this.wantsTea(state);
    if (!choice) return false;
    this.order('use', { slot: choice.slot });
    return true;
  }

  /** The two teas that do not heal are for Herr Glocke and for the platform. */
  wantsTea(state) {
    if (!state.finale && !hunted(state)) return null;
    const slot = state.inventory.findIndex(s => (s?.type === 'steady_tea' && !secondsLeft(state, 'steady'))
      || (s?.type === 'breath_tea' && !secondsLeft(state, 'breath')));
    return slot < 0 ? null : { slot };
  }

  /** Quiet moments: reload, and take the pistol back in hand. */
  tidy(state) {
    const { player } = state, best = this.weaponFor(state, 5, 1), slot = slotOf(state, player.weapon);
    if (!best) return false;
    if (best !== player.weapon) return this.equip(state, best);
    const { weapon } = world.items[player.weapon];
    if (!weapon.ammo || slot.loaded === weapon.mag || !countOf(state, weapon.ammo)) return false;
    return this.input.reload = true;
  }

  equip(state, type) {
    this.order('equip', { slot: state.inventory.findIndex(s => s?.type === type) });
    return true;
  }

  rounds(state, type) {
    const slot = slotOf(state, type);
    return slot ? slot.loaded + countOf(state, world.items[type].weapon.ammo) : 0;
  }

  weaponFor(state, d, toughness) {
    const shells = this.rounds(state, 'shotgun'), rounds = this.rounds(state, 'pistol');
    if (shells && d < 3.2 && (toughness > 120 || !rounds)) return 'shotgun';
    if (rounds) return 'pistol';
    return shells ? 'shotgun' : slotOf(state, 'knife') ? 'knife' : state.player.weapon;
  }

  nearestFoe(state) {
    const { player } = state, room = world.rooms[state.room], off = e => distance(e.pos, player.pos);
    return state.enemies.filter(e => e.room === state.room && UPRIGHT.includes(e.state) && !e.caught && off(e) < FIGHT
      && sees(room, player.pos, e.pos)).sort((a, b) => off(a) - off(b))[0];
  }

  /** Returns false if he would rather walk on: always from the one in the mask, except where there is no way out. */
  fight(state, foe) {
    const { player } = state, d = distance(foe.pos, player.pos);
    if (foe.type === 'guilty' && !state.finale) return false;
    const crowd = state.enemies.filter(e => e.room === state.room && UPRIGHT.includes(e.state)
      && distance(e.pos, player.pos) < 4);
    if (hunted(state) && distance(state.stalker.pos, player.pos) < 4) return false;
    const weapon = this.weaponFor(state, d, crowd.reduce((sum, e) => sum + e.hp, 0));
    if (!weapon || (weapon === 'knife' && d > 1.6)) return false;
    if (weapon !== 'knife' && !this.rounds(state, weapon)) return false;
    if (player.busy === 0 && weapon !== player.weapon) return this.equip(state, weapon);
    this.doing = `fighting ${foe.id}`;
    this.shoot(state, foe, weapon);
    return true;
  }

  shoot(state, foe, weapon) {
    const { player } = state, { range, spread } = world.items[weapon].weapon;
    this.input.aim = true;
    const aligned = Math.abs(bearing(player, foe.pos)) < spread, near = distance(foe.pos, player.pos) < range;
    if (player.busy > 0 || player.raised < 0.25 || !aligned || !near || this.trigger > 0) return;
    this.input.fire = true;
    this.trigger = world.items[weapon].weapon.cooldown + this.skill.slack;
  }

  /** The bell-headed one: a flare when he is close, otherwise keep moving. */
  flare(state) {
    const { player, stalker } = state, d = distance(stalker.pos, player.pos), slot = slotOf(state, 'flare_gun');
    if (!slot || slot.loaded + countOf(state, 'flares') === 0) return false;
    const near = this.nearestFoe(state);
    if (near && distance(near.pos, player.pos) < 1.8) return false;
    if (d >= 4 || !sees(world.rooms[state.room], player.pos, stalker.pos)) return false;
    if (player.busy === 0 && player.weapon !== 'flare_gun') return this.equip(state, 'flare_gun');
    this.doing = 'firing a flare';
    this.shoot(state, stalker, 'flare_gun');
    return true;
  }

  wants(state) {
    return nextTask(state, this.goal, this.saved);
  }

  carryOn(state) {
    if (hunted(state) && this.flare(state)) return;
    const task = this.wants(state);
    if (task.name !== this.task) Object.assign(this, { task: task.name, since: state.time });
    this.doing = task.name;
    if (task.at) return this.walkTo(state, task.at);
    if (state.prompt?.id === task.thing.id) {
      this.input.use = state.player.busy === 0 && this.trigger === 0;
      if (this.input.use) this.trigger = 0.25;
      if (this.input.use && task.thing.kind === 'save') this.saved = { ...state.flags };
      return;
    }
    const key = `${task.thing.id} ${[...thingsIn(world, state, state.room), ...slipsIn(world, state, state.room)].map(i => i.id)}`;
    if (this.stand?.key !== key) this.stand = { key, pos: spotFor(state, task.thing) };
    this.walkTo(state, this.stand.pos);
  }

  // -------------------------------------------------------------------------------------------------------- walking

  walkTo(state, goal) {
    const { player } = state, room = world.rooms[state.room], left = distance(player.pos, goal);
    this.rethink -= STEP;
    const others = this.dangers(state);
    if (others.length) {
      if (this.rethink <= 0) [this.heading, this.rethink] = [this.wayRound(state, goal, others), 0.1];
    } else {
      const next = nextPoint(room, RADIUS, player.pos, goal);
      this.heading = Math.atan2(next[1] - player.pos[1], next[0] - player.pos[0]);
    }
    if (left < 0.05 && !others.length) return;               // closer than the 12 cm by which spotFor() keeps things apart
    const off = wrap(this.heading - player.yaw);
    if (Math.abs(off) > 2.4 && left > 1 && player.spin === 0 && !player.spun) {
      return Object.assign(this.input, { move: -1, run: true });
    }
    this.input.turn = clamp(off / (world.player.turn * STEP), -1, 1);
    this.input.run = left > 1 || others.length > 0;
    this.input.move = Math.abs(off) < 0.5 ? 1 : 0;
  }

  /** Whoever he should keep away from now, with the distance to keep and how much it matters. */
  dangers(state) {
    const { player, stalker } = state;
    if (player.safe > 0.2) return [];                       // nobody can hurt or stop him: straight past them
    if ((state.time - this.since) % PATIENCE > PATIENCE - 5) return [];       // no way round: he runs for it
    const list = state.enemies.filter(e => e.room === state.room && UPRIGHT.includes(e.state) && !e.caught)
      .map(e => ({ pos: e.pos, keep: 1.7, weight: 6 }));
    const spent = stalker.rest > 0.4 || (stalker.state === 'swing' && stalker.timer < 0.7);
    if (hunted(state) && !spent) list.push({ pos: stalker.pos, keep: 2.6, weight: 9 });
    return list.filter(o => distance(o.pos, player.pos) < 5);
  }

  /** Looks a metre and a half ahead in sixteen directions and takes the best mix of short and safe. */
  wayRound(state, goal, others) {
    const room = world.rooms[state.room], { pos, yaw } = state.player;
    let best = Infinity, heading = yaw;
    for (let i = 0; i < 16; i++) {
      const angle = i * Math.PI / 8;
      let p = pos, risk = 0;
      for (let k = 0; k < 5; k++) {
        p = slide(room, p, RADIUS, Math.cos(angle) * 0.3, Math.sin(angle) * 0.3);
        for (const o of others) risk += o.weight / 5 * Math.max(0, o.keep * this.skill.care - distance(p, o.pos));
      }
      const turn = 0.25 * Math.abs(wrap(angle - yaw)), cost = risk + pathLength(room, RADIUS, p, goal) + turn
        + 0.3 * random(this.dice);
      if (cost < best) [best, heading] = [cost, angle];
    }
    return heading;
  }
}

/** The nearest place from which exactly this door, item or thing is the one within reach, and a little closer to it than he has to be. */
function spotFor(state, thing) {
  const best = spotWithin(state, thing, 0.15, 0.1) ?? spotWithin(state, thing, 0.02, 0.04);
  if (!best) throw new Error(`no place to reach ${thing.id} from`);
  return best;
}

/** `slack` metres closer than the reach, tried every `step` metres. A black slip comes before everything else but doors. */
function spotWithin(state, thing, slack, step) {
  const room = world.rooms[state.room], isDoor = room.doors.includes(thing), reach = isDoor ? DOOR_REACH : thing.radius ?? ITEM_REACH;
  const slips = slipsIn(world, state, state.room), isSlip = slips.includes(thing);
  const others = isSlip ? [] : [...thingsIn(world, state, state.room), ...room.interact.filter(i => i.kind !== 'trigger')];
  const rivals = [...room.doors, ...others].filter(t => t.id !== thing.id && distance(t.pos, thing.pos) > 1e-6);
  const hides = p => !isDoor && !isSlip && slips.some(t => distance(t.pos, p) < ITEM_REACH + 0.05);
  let best = null, shortest = Infinity;
  for (let r = 0; r < reach - slack; r += step) for (let i = 0; i < 24; i++) {
    const p = [thing.pos[0] + r * Math.cos(i * Math.PI / 12), thing.pos[1] + r * Math.sin(i * Math.PI / 12)];
    const free = settle(room, p, RADIUS + 0.03);
    if (!free || distance(p, free) > 1e-6 || rivals.some(t => distance(t.pos, p) < r + 0.12) || hides(p)) continue;
    const length = pathLength(room, RADIUS, state.player.pos, p);
    if (length < shortest) [best, shortest] = [p, length];
  }
  return best;
}
