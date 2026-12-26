/**
 * What a telephone or a tablet needs around the game, and only there: nothing zooms or scrolls by accident, the screen stays awake
 * while he plays, and the whole screen is used where the browser allows it. Every part that a browser does not have is left out silently.
 */
const AGAIN = 10000;             // milliseconds until a refused request to stay awake is repeated: the battery may have been low
const root = document.documentElement;
const enter = root.requestFullscreen ?? root.webkitRequestFullscreen, leave = document.exitFullscreen ?? document.webkitExitFullscreen;
const isFull = () => Boolean(document.fullscreenElement ?? document.webkitFullscreenElement);

/** Can the browser give the whole screen to the game? On an iPhone only a game on the home screen has it, and that one has it anyway. */
export const canFill = Boolean(enter) && Boolean(document.fullscreenEnabled ?? document.webkitFullscreenEnabled);

/** touching(): fingers are what he plays with. */
export function createPhone({ touching, settings }) {
  /** Is there something under the finger that scrolls, or a slider? Everything else would move the whole page. */
  function moves(target) {
    for (let el = target; el instanceof Element && el !== document.body; el = el.parentElement) {
      if (el.type === 'range' || (el.scrollHeight > el.clientHeight + 1 && /auto|scroll/.test(getComputedStyle(el).overflowY))) return true;
    }
    return false;
  }
  addEventListener('touchmove', (e) => { if (e.cancelable && (e.touches.length > 1 || !moves(e.target))) e.preventDefault(); }, { passive: false });
  for (const pinch of ['gesturestart', 'gesturechange', 'dblclick']) addEventListener(pinch, (e) => { if (touching()) e.preventDefault(); }, { passive: false });

  let lock = null, asking = false, notBefore = 0;
  async function ask() {
    asking = true;
    try {
      lock = await navigator.wakeLock.request('screen');
      lock.addEventListener('release', () => { lock = null; });      // the browser takes it back when the page is hidden
    } catch { notBefore = performance.now() + AGAIN; }
    asking = false;
  }

  /** Call it from a tap: browsers give the whole screen to nothing else. Where it works, the picture also stays lying. */
  async function fill(on) {
    if (!canFill || on === isFull()) return;
    try {
      await (on ? enter.call(root, { navigationUI: 'hide' }) : leave.call(document));
      if (on) await screen.orientation?.lock?.('landscape');
    } catch { /* it stays as it is, and the sign asks to turn the telephone */ }
  }

  /* A browser gives the whole screen only to a finger. If the night has begun without one, or the telephone was used for something else in between, the
   * next touch asks again. Whoever leaves the whole screen himself is left alone until the next night. */
  let wants = false;
  const wished = () => canFill && touching() && settings.fullScreen;
  addEventListener('touchend', () => { if (wants && wished() && !isFull()) fill(true); }, { capture: true, passive: true });
  for (const change of ['fullscreenchange', 'webkitfullscreenchange']) document.addEventListener(change, () => { if (isFull()) wants = false; });
  document.addEventListener('visibilitychange', () => { if (document.hidden && isFull()) wants = true; });

  return {
    fill,
    /** A night begins or goes on. */
    begin() { if (wished()) { wants = true; fill(true); } },
    /** Once per frame. playing: something of the night is on the screen, and nobody has paused. */
    sync(playing) {
      const wanted = playing && touching() && !document.hidden;
      if (!wanted) { lock?.release(); lock = null; } else if (!lock && !asking && navigator.wakeLock && performance.now() > notBefore) ask();
    },
    get awake() { return Boolean(lock); },
  };
}
