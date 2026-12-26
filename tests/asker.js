/**
 * Somebody who asks "What now?" all the time and does what it says, in this room or through the next door on the way: first the case, if `early` as soon as the
 * help offers it, otherwise once Christoph is free, then the ring, and in between the goal. He takes what shines in the room he is in, and at the
 * Midnight Clock the names that are left in the notebook.
 */
import assert from 'node:assert/strict';
import { namesLeft } from '../web/js/sim/evidence.js';
import { tasks, wayTo } from '../web/js/sim/help.js';
import { Bot } from './bot.js';
import { thingIn, world } from './driver.js';
import { holdOut, lootIn } from './plan.js';

export class Asker extends Bot {
  wants(state) {
    if (state.finale) return holdOut(state, 'midnight');
    const loot = lootIn(state);
    if (loot) return { thing: loot, name: `taking ${loot.id}` };
    const all = tasks(world, state), early = this.goal.early || state.flags.rescued;
    const task = (early && all.find(({ night }) => night)) || all.find(({ id }) => id === 'ring') || all.find(({ night }) => !night);
    const thing = task.id === 'ring' && state.flags.rescued ? thingIn('boiler', 'boiler_ring_together') : task.thing;
    return { thing: task.room === state.room ? thing : wayTo(world, state, task.room)[0], name: task.id };
  }

  accuse(state) {
    for (const [column, names] of Object.entries(namesLeft(world, state))) assert.equal(names.length, 1, `one name is left: ${column}`);
    super.accuse(state);
  }
}
