/** Jhon: tank steering, quick turn, limping, and which of the things he can do comes first. */
import { roomOf, setAnim } from './bus.js';
import { runFactor } from './brewing.js';
import { aimAndFire, finishReload, fire, lowerWeapon, recoil, reload } from './combat.js';
import { turnTo, wrap } from './geometry.js';
import { PICK_UP, reach, use } from './interact.js';
import { isStroking, strokeOlivia } from './olivia.js';
import { stepBy } from './walk.js';

const SPIN = 11;                // rad/s of the quick half turn
const FACE = 10;                // rad/s with which he turns to where a thumb points, walking on as he does
const HURRY = 1.45;             // limping with `run` held
const STEPS = {                 // footsteps: how loud, and how far they are heard by the Steeped
  walk: { gain: 0.35, stride: 0.72, noise: 1.6 },
  run: { gain: 0.6, stride: 1.15, noise: 4.5 },
};

export function updatePlayer(g) {
  const { state: { player }, input, dt } = g;
  player.safe = Math.max(0, player.safe - dt);
  if (player.heldBy) {
    if (input.use) player.struggle++;
    return;
  }
  if (player.busy > 0) {
    player.busy = Math.max(isStroking(g) ? PICK_UP + dt : 0, player.busy - dt);        // he stays down as long as the button is held
    if (player.action === 'shoot') recoil(g);
    if (['take', 'pickup'].includes(player.action)) reach(g);
    if (player.busy > 0) return;
    if (player.action === 'reload') finishReload(g);
    player.action = null;
  }
  if (player.spin > 0) return spin(player, dt);
  if (input.aim && player.weapon) return aimAndFire(g);
  lowerWeapon(player);
  if (input.use && use(g)) return;
  if (input.pet && strokeOlivia(g)) return;
  if (input.reload && player.weapon) return reload(g);
  if (input.fire && player.weapon === 'knife') return swing(g);
  walk(g);
}

function swing(g) {
  g.state.player.aim = 0;
  fire(g);
  g.state.player.aim = null;
}

function spin(player, dt) {
  const angle = Math.min(player.spin, SPIN * dt);
  player.spin -= angle;
  player.yaw = wrap(player.yaw + angle);
  setAnim(player, 'walk');
}

function walk(g) {
  const { world, state: { player }, input, dt } = g, def = world.player;
  const backwards = input.move < -0.1, moving = backwards || input.move > 0.1;
  if (input.run && backwards) {
    if (!player.spun) player.spin = Math.PI;
    player.spun = true;
  } else {
    player.spun = false;
  }
  if (player.spin > 0) return setAnim(player, 'walk');

  const straight = Number.isFinite(input.face);
  player.yaw = straight ? turnTo(player.yaw, input.face, FACE * dt) : wrap(player.yaw + input.turn * def.turn * dt);
  const limping = player.hp < def.limpBelow;
  if (!moving) return setAnim(player, Math.abs(input.turn) > 0.2 ? 'walk' : 'idle');

  const running = input.run && !backwards && !limping;
  let speed = backwards ? def.back : running ? def.run * runFactor(g.state) : def.walk;
  if (limping) speed = Math.min(speed, def.limp * (input.run ? HURRY : 1));
  if (straight) speed *= Math.max(0.15, Math.cos(input.face - player.yaw));
  const way = Math.min(1, Math.abs(input.move)) * Math.sign(input.move) * speed * dt;
  const step = STEPS[running ? 'run' : 'walk'];
  setAnim(player, limping ? 'limp' : backwards ? 'back' : running ? 'run' : 'walk');
  stepBy(g, player, def.radius, Math.cos(player.yaw) * way, Math.sin(player.yaw) * way,
    { ...step, name: `step_${roomOf(g).surface}` });
  g.noise = Math.max(g.noise, step.noise);
}
