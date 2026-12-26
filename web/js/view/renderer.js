/** Puts the picture together: room, bodies, things, water, snow, sprites, grade. The only view module that main.js uses. */
import { createActors, snapshot } from './actors.js';
import { createBackground } from './background.js';
import { makeCamera, project } from './camera.js';
import { createCharacters, loadModel } from './character.js';
import { createEffects } from './effects.js';
import { createFrame } from './frame.js';
import { createContext, createTarget } from './gl.js';
import { createItems, lying, MUZZLES } from './items.js';
import { createLighting } from './lighting.js';
import { createRoomLoader } from './loader.js';
import { clamp, transform } from './math.js';
import { createParticles } from './particles.js';
import { createPost } from './post.js';
import { createRelight } from './relight.js';
import { createShadows } from './shadows.js';
import { createSnow } from './snow.js';
import { createWater } from './water.js';
import { thingsIn } from '../sim/building.js';
import { hurry, LATER, NOW } from '../line.js';
import { slipsIn } from '../sim/evidence.js';
import { ACT2_STAND_INS, ANIMS, DOOR_SECONDS, STAND_INS } from '../sim/types.js';

const FADE_SECONDS = 2.5;
const JOLT = { player_hurt: 0.006, player_held: 0.003, shot: 0.0015 };   // events that shake the picture, share of its width

export { snapshot };

const FIRST = ['jhon', 'items'];         // without these there is no game; the others are in no hurry before he goes through the first door

/** Fills `models` with every figure and the items, first those without whom there is no game; the others when the line has time.
 *  Where a figure or a clip of The Night of the Masks is missing, another one stands in. Returns two promises, first and all, and now(), which
 *  says that somebody waits for all of them. */
function loadModels(gl, models, size) {
  const { models: others, clips } = ACT2_STAND_INS;
  let when = NOW;
  async function load(name) {
    const model = await loadModel(gl, name, size, when).catch((error) => { if (!others[name]) throw error; });
    if (!model) return;
    if (name === 'jhon') for (const [clip, other] of Object.entries(STAND_INS)) model.clips[clip] ??= model.clips[other];
    for (const [clip, other] of Object.entries(clips)) if (ANIMS[name]?.includes(clip)) model.clips[clip] ??= model.clips[other];
    models[name] = model;
  }
  const first = Promise.all(FIRST.map(load));
  when = LATER;
  const all = first.then(async () => {
    for (const name of Object.keys(ANIMS)) if (!FIRST.includes(name)) await load(name);
    for (const [name, other] of Object.entries(others)) models[name] ??= models[other];
  });
  return { first, all, now() { when = NOW; hurry((url) => url.startsWith('assets/chars/')); } };
}

/** settings.reducedEffects is read every frame, so the switch works at once. level: see quality.js; lines, samples and neighbours may change.
 *  The figures are still on their way when it returns: preload() waits for them, so the title need not. */
export function createRenderer(canvas, world, settings, level) {
  const gl = createContext(canvas);
  const rooms = createRoomLoader(gl, world, level);
  const masks = Object.fromEntries(world.case.columns[0].options.map(({ id, mask }) => [id, mask]));
  const frame = createFrame(gl), shadows = createShadows(gl), relight = createRelight(gl, level), background = createBackground(gl, level), characters = createCharacters(gl);
  const water = createWater(gl), snow = createSnow(gl), particles = createParticles(gl), post = createPost(gl);
  const lighting = createLighting(), effects = createEffects(lighting);
  const cameras = Object.fromEntries(Object.entries(world.rooms).map(([id, r]) => [id, Object.fromEntries(r.cameras.map((c) => [c.id, makeCamera(c)]))]));
  const models = {}, figures = loadModels(gl, models, level.atlas);
  let items = null, actors = null, complete = false, alone = true;      // alone: a new night, in its first room there is nobody but Jhon
  figures.first = figures.first.then(() => {
    items = createItems(characters, models.items);
    actors = createActors(characters, items, lighting, models, masks);
  });
  figures.first.catch(() => {});         // whoever waits for them in preload() hears of a failure
  figures.all.then(() => { complete = true; }, () => {});
  let target = null, time = 0, room = null, fade = 0, shake = 0, mistFrom = [0.5, 0.5], camera = null, bodies = [];
  gl.enable(gl.DEPTH_TEST);
  gl.depthFunc(gl.LEQUAL);

  const holds = (state) => (when) => when.every((f) => (f[0] === '!' ? !state.flags[f.slice(1)] : state.flags[f]));

  /** Where a door is in the current picture; the mist comes from there. */
  function onScreen(door) {
    const { x, y, depth } = project(camera, [...world.rooms[room].doors.find((d) => d.id === door).pos, 1.2]);
    return depth > 0 ? [x, y] : [1 - x, 1.2];
  }

  /** The lamp that swings, as places in the current picture; null if there is none or it hangs behind the camera. */
  function hanging({ list, swinging }) {
    if (swinging < 0) return null;
    const { pos, hang } = list[swinging], [hook, rest, now] = [hang.hook, hang.rest, pos].map((p) => project(camera, p));
    return Math.min(hook.depth, rest.depth) > 0.3 ? { hook, rest, now } : null;
  }

  /** The shot leaves the weapon where it was last drawn; the rules only know roughly where that is. */
  function muzzle({ weapon, from }) {
    const held = bodies.find((b) => b.key === 'jhon')?.held;
    return held ? transform(held.matrix, MUZZLES[weapon]).slice(0, 3) : from;
  }

  function mist({ transition }) {
    if (!transition) return { amount: 0, from: mistFrom, lifting: false };
    const t = transition.t / DOOR_SECONDS, lifting = t >= 0.5;
    return { amount: clamp((lifting ? 1 - t : t) / 0.46, 0, 1), from: mistFrom, lifting };
  }

  return {
    gl,
    cameraOf: (state) => cameras[state.room][state.camera],

    /** Loads the pictures of a room and of its neighbours. Resolves when the room itself can be drawn. begun: a night that is taken up again,
     *  in which somebody may stand in the first room. */
    preload(id, begun = false) {
      alone &&= !begun;
      const jhonOnly = alone && id === world.start.room;
      if (!jhonOnly) figures.now();
      return Promise.all([rooms.enter(id), figures.first, !jhonOnly && figures.all]);
    },
    ready: (id) => actors !== null && rooms.has(id) && (complete || (alone && id === world.start.room)),

    /** Call after a new game, a loaded game or an event `room`. */
    enter(state) {
      room = state.room;
      camera = cameras[room][state.camera];         // he may open a door before the first picture is drawn
      lighting.enter(world.rooms[room]);
      effects.enter(world.rooms[room], settings.reducedEffects);
      water.enter(world.rooms[room], holds(state));
      snow.enter(world.rooms[room]);
      relight.enter(world.rooms[room]);
      actors.enter(world.rooms[room]);
    },

    /** How fast they dance, see actors.js; nobody does before the figures are there. */
    dance: (speed) => actors?.dance(speed),

    handle(event, state) {
      effects.handle(event.type === 'shot' ? { ...event, from: muzzle(event) } : event);
      if (event.type in JOLT && !settings.reducedEffects) shake = Math.max(shake, JOLT[event.type]);
      const body = ['enemy_fall', 'enemy_rise'].includes(event.type) && state.enemies.find((e) => e.id === event.id);
      if (body) effects.slump([...body.pos, 0.15]);         // when the car leaves in the same step, he is gone already
      if (event.type === 'blackout') lighting.blackout(event.seconds);
      if (event.type === 'sound' && event.name === 'lights_on') lighting.allOn();
      if (event.type === 'mode' && event.mode === 'door') {
        mistFrom = onScreen(state.transition.door);
        rooms.coming(world.rooms[room].doors.find((d) => d.id === state.transition.door).to);
      }
    },

    resize(width, height) {
      const h = Math.min(height, level.lines), w = Math.round(h * width / height);
      canvas.width = w;
      canvas.height = h;
      target?.dispose();
      target = createTarget(gl, w, h, level.samples);
    },

    /** before, now: snapshots; t: 0..1 between them; dt: seconds since the last picture, 0 while paused. */
    draw(state, before, now, t, dt) {
      time += dt;
      if (world.dialogue[state.dialogue?.id]?.offstage) before = now = { ...now, bodies: [] };
      const calm = settings.reducedEffects, place = world.rooms[room], view = rooms.view(room, state.camera, state);
      camera = cameras[room][state.camera];
      water.update(dt, holds(state));
      const lights = lighting.update(dt, time, calm);
      bodies = actors.update(before, now, t, dt);
      const things = [...thingsIn(world, state, room), ...slipsIn(world, state, room).map((spot) => ({ ...spot, type: 'slip' }))];
      const stands = (place.things ?? []).filter(({ when }) => holds(state)(when)).map((thing) => items.standing(thing));
      const mouths = bodies.filter((b) => b.key === 'jhon' || b.key === 'christoph')
        .map((b) => ({ pos: b.mouth, forward: [Math.cos(b.yaw), Math.sin(b.yaw), 0], effort: now.hurry }));
      effects.update(dt, time, mouths);

      frame.upload(camera, time, lights, { haze: place.haze, exposure: world.exposure + camera.grade });
      gl.disable(gl.BLEND);
      shadows.render([...bodies, ...stands], lights.list);
      relight.draw(view.depth, shadows.texture, lights);
      target.begin();
      background.draw(view, relight.texture, 2 ** camera.grade, hanging(lights));
      actors.draw(shadows.texture);
      for (const i of things) items.draw(i.type, lying(i), shadows.texture);
      for (const { type, matrix, seen, tiles } of stands) items.draw(type, matrix, shadows.texture, seen, tiles);
      water.draw(view);
      snow.draw();
      particles.draw(effects.sprites(time, things.map(({ type, pos }) => ({ pos, slip: type === 'slip', main: ['key', 'weapon'].includes(world.items[type]?.kind) }))), view.depth, target.width, target.height);
      target.finish();
      fade = state.mode === 'dead' ? Math.min(1, fade + dt / FADE_SECONDS) : 0;
      shake *= Math.exp(-7 * dt);
      post.draw(target.texture, { time, calm, mist: mist(state), fade, shake, width: target.width, height: target.height });
    },
  };
}
