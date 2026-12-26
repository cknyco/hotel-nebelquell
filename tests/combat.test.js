/** Weapons, the Steeped, being held, and getting hurt. */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { cameraFor } from '../web/js/sim/camera.js';
import { distance } from '../web/js/sim/geometry.js';
import { arranged, check, hold, names, press, sounds, world } from './driver.js';

/** Jhon at one end of the dining hall's middle aisle with a weapon, and Steeped further down it. */
function duel({ weapon = 'pistol', rounds = 8, foes = [[6, 4.6]], seed = 1, type = 'steeped_a' } = {}) {
  return arranged(state => {
    Object.assign(state, { room: 'dining', camera: cameraFor(world.rooms.dining, [2, 4.6], '') });
    Object.assign(state.player, { pos: [2, 4.6], yaw: 0, weapon });
    const { ammo } = world.items[weapon].weapon;
    state.inventory[1] = ammo && { type: weapon, count: 1, loaded: rounds };
    state.inventory[2] = ammo && { type: ammo, count: 5 };
    const model = state.enemies[0];
    state.enemies = foes.map((pos, i) => ({ ...model, id: `foe_${i}`, type, room: 'dining', pos, yaw: Math.PI, hp: 90 }));
  }, seed);
}

const aimAndFire = (state, input = {}) => {
  const events = hold(state, 0.6, { aim: true, ...input });
  return [...events, ...press(state, { aim: true, fire: true, ...input })];
};

test('aiming turns him to the nearest target and the shot hits it', () => {
  const state = duel({ foes: [[6, 4.6], [3.4, 5.6]] });
  state.player.yaw = -2;
  const events = aimAndFire(state), [shot] = names(events, 'shot');
  assert.equal(shot.hit, 'foe_1');
  assert.ok([65, 40].includes(state.enemies[1].hp), 'one hit, or a critical one');
  assert.equal(state.inventory[1].loaded, 7);
  assert.ok(sounds(events).includes('pistol_shot') && sounds(events).includes('hit_crust'));
});

test('tall furniture stops shots, tables do not', () => {
  const state = arranged(s => {
    s.room = 'lobby';
    Object.assign(s.player, { pos: [2.4, 3.85], yaw: 0, weapon: 'pistol' });
    s.inventory[1] = { type: 'pistol', count: 1, loaded: 8 };
    s.enemies = [{ ...s.enemies[0], id: 'foe', room: 'lobby', pos: [4.6, 3.85], state: 'hit', timer: 9 }];
  });
  const [shot] = names(aimAndFire(state), 'shot');
  assert.equal(shot.hit, null);
  assert.ok(Math.abs(shot.to[0] - 3.2) < 0.01, 'the bullet stops at the pillar');

  const across = duel({ foes: [[6, 5.5]] });
  Object.assign(across.player, { pos: [6, 0.6] });
  assert.equal(names(aimAndFire(across), 'shot')[0].hit, 'foe_0');
});

test('buckshot hits everyone in its cone and throws them down; a bullet hits one', () => {
  const foes = [[4, 4.4], [4.2, 5.1]];
  const blast = duel({ weapon: 'shotgun', rounds: 2, foes });
  aimAndFire(blast);
  assert.deepEqual(blast.enemies.map(e => e.state), ['fall', 'fall']);
  const bullet = duel({ foes });
  aimAndFire(bullet);
  assert.equal(bullet.enemies.filter(e => e.hp < 90).length, 1);
});

test('an empty weapon clicks and is reloaded, which takes time and uses rounds', () => {
  const state = duel({ rounds: 0, foes: [] });
  const events = aimAndFire(state);
  assert.ok(sounds(events).includes('dry_fire'));
  assert.equal(names(events, 'shot').length, 0);
  assert.equal(state.inventory[1].loaded, 0, 'not loaded before the time is up');
  hold(state, world.items.pistol.weapon.reload + 0.1);
  assert.equal(state.inventory[1].loaded, 5);
  assert.equal(state.inventory[2], null);
});

test('aiming low is the only way to hit what lies on the floor, aiming high finds the head', () => {
  const lying = () => {
    const state = duel({ foes: [[4, 4.6]] });
    Object.assign(state.enemies[0], { state: 'down', timer: 99, anim: 'down' });
    return state;
  };
  const level = lying(), low = lying();
  aimAndFire(level);
  aimAndFire(low, { move: -1 });
  assert.equal(level.enemies[0].hp, 90);
  assert.ok(low.enemies[0].hp < 90);

  let critical = 0;
  for (let seed = 1; seed <= 200; seed++) {
    const state = duel({ foes: [[4, 4.6]], seed });
    aimAndFire(state, { move: 1 });
    if (state.enemies[0].hp === 40) critical++;
  }
  assert.ok(critical > 45 && critical < 95, `${critical} of 200`);
});

test('the knife works at arm\'s length, with and without aiming', () => {
  const state = duel({ weapon: 'knife', foes: [[2.9, 4.6]] });
  const events = press(state, { fire: true });
  assert.equal(names(events, 'enemy_hit').length, 1);
  assert.equal(names(events, 'shot').length, 0);
  assert.ok(sounds(events).includes('hit_knife'));
});

test('a Steeped notices him, comes closer, lunges and holds on; pressing use shakes it off', () => {
  const state = duel({ weapon: 'knife' });
  const events = hold(state, 12, {}, s => s.player.heldBy);
  assert.ok(sounds(events).includes('steeped_alert') && sounds(events).includes('steeped_lunge'));
  assert.equal(state.player.heldBy, 'foe_0');
  assert.deepEqual([state.player.anim, state.enemies[0].state], ['grabbed', 'bite']);
  let presses = 0;
  while (state.player.heldBy) {
    presses++;
    press(state, { use: true });
    hold(state, 0.08);
  }
  assert.ok(presses <= 7, `${presses} presses`);
  assert.equal(state.player.hp, 100);
});

test('without a struggle it bites twice and lets go, and cannot grab again at once', () => {
  const state = duel({ weapon: 'knife' });
  hold(state, 12, {}, s => s.player.heldBy);
  const events = hold(state, 3, {}, s => !s.player.heldBy);
  assert.equal(names(events, 'player_hurt').length, 2);
  assert.equal(state.player.hp, 100 - 2 * world.enemyTypes.steeped_a.bite);
  hold(state, 1.8);
  assert.equal(state.player.heldBy, null);
});

test('running away from a lunge works', () => {
  const state = duel({ weapon: 'knife' });
  hold(state, 12, {}, s => s.enemies[0].state === 'lunge');
  state.player.yaw = Math.PI;
  hold(state, 0.5, { move: 1, run: true });
  assert.equal(state.player.heldBy, null);
});

test('about a third of them get up once more, and then stay down', () => {
  let back = 0;
  for (let seed = 1; seed <= 150; seed++) {
    const state = duel({ weapon: 'shotgun', rounds: 2, foes: [[4, 4.6]], seed });
    const [fall] = names(aimAndFire(state), 'enemy_fall'), [foe] = state.enemies;
    if (!fall.dead) back++;
    const events = hold(state, 13, {}, s => s.player.heldBy);
    assert.equal(names(events, 'enemy_rise').length, fall.dead ? 0 : 1);
    if (fall.dead) assert.deepEqual([foe.state, foe.anim, foe.hp], ['dead', 'down', 0]);
  }
  assert.ok(back > 25 && back < 70, `${back} of 150`);
});

test('dormant Steeped cannot be hurt, do not block, and wake when he comes near', () => {
  const state = arranged(s => {
    s.room = 'dining';
    Object.assign(s.player, { pos: [7.6, 4.7], yaw: 0, weapon: 'pistol' });
    s.inventory[1] = { type: 'pistol', count: 1, loaded: 8 };
    s.enemies = s.enemies.filter(e => e.id === 'dining_2');
  });
  const [foe] = state.enemies;
  aimAndFire(state, { move: -1 });
  assert.deepEqual([foe.state, foe.hp], ['dormant', 100]);
  hold(state, 1, { move: 1 }, () => foe.state !== 'dormant');
  assert.equal(foe.state, 'rise');
  assert.ok(distance(state.player.pos, foe.pos) > 1.9);
});

test('a waiting Steeped rises its delay after the condition holds', () => {
  const state = arranged(s => {
    s.room = 'kitchen';
    Object.assign(s.player, { pos: [7, 6.5] });
    s.enemies = s.enemies.filter(e => e.id === 'kitchen_2');
  });
  hold(state, 5);
  assert.equal(state.enemies[0].state, 'dormant');
  state.flags.gallery_key_taken = true;
  hold(state, 1.4);
  assert.equal(state.enemies[0].state, 'dormant');
  hold(state, 0.2);
  assert.equal(state.enemies[0].state, 'rise');
});

test('at zero he falls, the game stops, and nothing more happens to him', () => {
  const state = duel({ weapon: 'knife' });
  state.player.hp = 10;
  const events = hold(state, 20, {}, s => s.mode === 'dead');
  assert.equal(names(events, 'dead').length, 1);
  assert.deepEqual([state.player.hp, state.player.anim, state.player.heldBy, state.music], [0, 'die', null, 'mus_dead']);
  assert.equal(names(hold(state, 5, { move: 1, fire: true }), 'player_hurt').length, 0);
  check(state);
});
