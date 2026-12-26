/** Balance report: `node tests/report.js [games] [skill] [difficulty] [ending]` plays that many games per ending and prints the averages. The
 *  three endings of The Night of the Masks are played with a tour of the whole house. */
import { TEAS } from '../web/js/sim/brewing.js';
import { Bot, SKILL } from './bot.js';
import { playToTheEnd, types, world } from './driver.js';

const games = Number(process.argv[2] ?? 10), difficulty = process.argv[4] ?? 'normal', mean = list => list.reduce((a, b) => a + b, 0) / list.length;
const healing = state => state.inventory.reduce((sum, s) => sum + (s && (TEAS[s.type]?.heal ?? world.items[s.type].heal) || 0) * (s?.count ?? 0), 0);
const rounds = (state, ammo) => state.inventory.reduce((sum, s) => sum + (s?.type === ammo ? s.count : 0)
  + (s?.loaded && world.items[s.type].weapon.ammo === ammo ? s.loaded : 0), 0);

for (const skill of process.argv[3] ? [process.argv[3]] : Object.keys(SKILL)) for (const ending of process.argv[5] ? [process.argv[5]] : [...types.ENDINGS, ...types.ACT2_ENDINGS]) {
  const runs = [], where = {};
  for (let seed = 1; seed <= games; seed++) {
    const run = playToTheEnd(new Bot(seed, { ending, skill, tour: types.ACT2_ENDINGS.includes(ending) }), seed, { difficulty });
    if (run.state.ending !== ending) throw new Error(`${skill} ${seed}: ${run.state.ending} instead of ${ending}`);
    runs.push(run);
    for (const { room, by } of run.deaths) where[`${room} ${by}`] = (where[`${room} ${by}`] ?? 0) + 1;
  }
  const average = of => mean(runs.map(of)).toFixed(1);
  console.log(`${skill.padEnd(8)}${ending.padEnd(9)}`,
    `minutes ${average(r => r.state.time / 60)}  damage ${average(r => r.hurt)}`,
    ` deaths per game ${average(r => r.deaths.length)}`,
    ` found: rounds ${average(r => r.found.pistol_ammo ?? 0)} shells ${average(r => r.found.shells ?? 0)} flares ${average(r => r.found.flares ?? 0)}`,
    ` left: rounds ${average(r => rounds(r.state, 'pistol_ammo'))} shells ${average(r => rounds(r.state, 'shells'))}`,
    `flares ${average(r => rounds(r.state, 'flares'))} healing ${average(r => healing(r.state))} hp`, JSON.stringify(where));
}
