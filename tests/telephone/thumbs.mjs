/** What two thumbs can do in the emulated telephone, for play.mjs and upstairs.mjs. Every wish goes in as a touch of the browser; into the game it looks only as
 *  a player looks at the picture: where Jhon is, and what stands at the prompt. */
export function createThumbs({ page, hand }) {
  const { width, height } = page.viewportSize(), rest = [width * 0.17, height * 0.72], look = (f, x) => page.evaluate(f, x), wait = (ms) => page.waitForTimeout(ms);
  const screen = () => look(() => document.getElementById('ui').dataset.screen);

  async function tap(what, i = 0) {
    const { x, y, width: w, height: h } = await page.locator(what).nth(i).boundingBox({ timeout: 5000 });
    await hand.tap(x + w / 2, y + h / 2);
    await wait(180);
  }
  const control = async (name) => { await hand.tap(...await hand.at(name)); await wait(300); };
  /** Whatever has come up is read and put away. */
  async function clear() {
    for (let i = 0; i < 60; i++) {
      const now = await screen();
      if (now === 'dialogue') await hand.tap(width / 2, height * 0.4); else if (now === 'note') await tap('.reader-foot:visible [data-key=close]'); else return;
      await wait(150);
    }
  }
  const use = async () => { await control('use'); await clear(); };

  /** The left thumb pushes where the way goes on in the picture, until Jhon is near or the prompt says what he came for. */
  async function walk(to, prompt = null, run = false) {
    let down = false;
    for (let i = 0; i < 300; i++) {
      const now = await look(async (goal) => {
        const { nextPoint } = await import('/js/sim/nav.js'), { state, world, renderer } = window.__game, { pos } = state.player, [x, y] = nextPoint(world.rooms[state.room], 0.34, pos, goal), { forward } = renderer.cameraOf(state);
        return { off: Math.hypot(goal[0] - pos[0], goal[1] - pos[1]), push: Math.atan2(y - pos[1], x - pos[0]) - Math.atan2(forward[1], forward[0]) + Math.PI / 2, prompt: state.prompt?.id };
      }, to);
      if (['dialogue', 'note'].includes(await screen())) { if (down) await hand.up(1); down = false; await clear(); continue; }
      if (prompt ? now.prompt === prompt : now.off < 0.45) break;
      if (!down) await hand.down(1, ...rest);
      down = true;
      await hand.move(1, rest[0] + Math.cos(now.push) * (run ? 70 : 48), rest[1] - Math.sin(now.push) * (run ? 70 : 48));
      await wait(60);
    }
    if (down) await hand.up(1);
    await wait(100);
  }

  return { look, wait, screen, tap, control, clear, use, walk };
}
