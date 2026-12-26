/** Moments of the game for the measurements: walking, a fight, being held, picking something up. Each function runs in the page. */

/** Puts Jhon into a room at such a moment. Returns where to put the fingers: 'walk' | 'fire' | null. talk: a line of Christoph instead. */
export async function stage({ room, moment, seed = 1, still = false }) {
  const game = window.__game, { world } = game, [{ createGame, step }, { cameraFor }, { settle, inside }] = await Promise.all(['game', 'camera', 'geometry'].map((name) => import(`/js/sim/${name}.js`)));
  const idle = { move: 0, turn: 0, run: false, aim: false, fire: false, use: false, reload: false, ui: null }, state = createGame(world, seed, 'normal'), place = world.rooms[room];
  step(world, state, idle, 1 / 60);
  while (state.mode === 'dialogue') step(world, state, { ...idle, ui: { cmd: 'next' } }, 1 / 60);
  const hints = { walk: 'walk', fight: 'fire', held: 'free', pick: 'take' }, all = ['walk', 'run', 'take', 'pockets', 'aim', 'fire', 'free', 'reload', 'heal'];
  /** The free spot nearest to the middle of what a camera shows, and one beside it. */
  const free = (x, y) => { const at = settle(place, [x, y], 0.35); return at && Math.hypot(at[0] - x, at[1] - y) < 0.05 ? at : null; }, [w, d] = place.size, spots = [];
  for (let x = 0.5; x < w; x += 0.5) for (let y = 0.5; y < d; y += 0.5) if (free(x, y) && inside([x, y], place.cameras[0].zone)) spots.push([x, y]);
  const near = ([x, y]) => (a, b) => Math.hypot(a[0] - x, a[1] - y) - Math.hypot(b[0] - x, b[1] - y), thing = place.items[0], middle = [...spots].sort(near([w / 2, d / 2]))[0];
  const pos = moment === 'pick' && thing ? [...spots].sort(near(thing.pos))[0] : middle, beside = [...spots].sort((a, b) => Math.abs(Math.hypot(a[0] - pos[0], a[1] - pos[1]) - 1.6) - Math.abs(Math.hypot(b[0] - pos[0], b[1] - pos[1]) - 1.6))[0];
  Object.assign(state, { room, visited: [...new Set(['lobby', 'corridor', room])], camera: cameraFor(place, pos, ''), enemies: [], hints: { now: hints[moment], left: 99, pause: 0, over: all.filter((name) => name !== hints[moment]) } });
  Object.assign(state.player, { pos, yaw: Math.atan2(beside[1] - pos[1], beside[0] - pos[0]), weapon: 'pistol', hp: moment === 'held' ? 45 : 100 });
  state.companion.room = state.companion.room === room ? null : state.companion.room;
  state.inventory[1] = { type: 'pistol', count: 1, loaded: 5 };
  state.inventory[2] = { type: 'pistol_ammo', count: 12 };
  if (moment === 'fight' || moment === 'held') {
    state.enemies.push({ id: 'foe', type: 'steeped_a', room, pos: beside, yaw: state.player.yaw + Math.PI, hp: 90, state: moment === 'held' ? 'bite' : 'chase', anim: moment === 'held' ? 'bite' : 'shamble', animTime: 0, timer: 0, rest: 0, unseen: 0, poise: 0, stride: 0, think: 0, way: null, waking: false, risen: false, shoved: 0 });
  }
  if (moment === 'held') state.player.heldBy = 'foe';
  if (still) game.renderer.ready = () => false;           // the rules wait, the display goes on
  await game.start(state);
  if (moment === 'pick') state.prompt = thing ? { kind: 'item', id: thing.id } : { kind: 'interact', id: place.interact.find(({ label }) => label)?.id };
  if (moment === 'pick' && !state.prompt.id) state.prompt = { kind: 'door', id: place.doors[0].id };
  return { walk: 'walk', fight: 'fire' }[moment] ?? null;
}

/** A night that is so far: he has been everywhere downstairs, and carries what he needs. Runs in the page. change: code that gets the state `s`, `world` and
 *  `found(n)`: so many slips, and what they rule out is struck out. difficulty: of the night. */
export async function begin([where, change, difficulty = 'relaxed']) {
  const game = window.__game, { world } = game, { createGame, step } = await import('/js/sim/game.js'), { settle } = await import('/js/sim/geometry.js');
  const idle = { move: 0, turn: 0, run: false, aim: false, fire: false, use: false, reload: false, ui: null }, s = createGame(world, 1, difficulty), place = world.rooms[where];
  step(world, s, idle, 1 / 60);
  while (s.mode === 'dialogue') step(world, s, { ...idle, ui: { cmd: 'next' } }, 1 / 60);
  Object.assign(s, { room: where, visited: Object.keys(world.rooms), enemies: [], camera: place.cameras[0].id });
  Object.assign(s.flags, { pump_on: true, ...Object.fromEntries(place.interact.filter(({ kind }) => kind === 'trigger').map(({ id }) => [`done:${id}`, true])) });
  s.companion.room = null;
  s.hints.over = Object.keys((await import('/js/sim/hints.js')).HINTS);
  s.inventory[1] = { type: 'pistol', count: 1, loaded: 3 };
  s.inventory[2] = { type: 'pistol_ammo', count: 12 };
  s.player.weapon = 'pistol';
  const found = (count) => { s.case.found = world.case.facts.slice(0, count).map(({ id }) => id); s.journal = ['visited:corridor', ...s.case.found.map((id) => `slip:${id}`)]; delete s.case.marks; };
  s.player.pos = settle(place, [place.size[0] / 2, place.size[1] / 2], 0.35);
  new Function('s', 'world', 'found', change)(s, world, found);
  await game.start(s);
}

/** What is told at such a moment, all at once: the display has to choose. */
export function tell({ moment }) {
  const { state, ui, world } = window.__game, long = (texts) => texts.reduce((a, b) => (b.length > a.length ? b : a), ''), messages = Object.values(world.rooms).flatMap(({ interact, doors }) => [...interact.map(({ data }) => data?.text), ...doors.map(({ lock }) => lock?.text)]).filter(Boolean);
  ui.handle({ type: 'goal' }, state);
  ui.handle({ type: 'sound', name: 'steeped_lunge', gain: 1 }, state);
  if (moment !== 'walk') ui.handle({ type: 'player_hurt' }, state);
  if (moment === 'pick') ui.handle({ type: 'pickup', item: 'pistol_ammo', count: 8, id: 'x' }, state);
  if (moment !== 'walk') ui.handle({ type: 'message', text: long(messages) }, state);
}
