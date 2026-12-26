/**
 * Their songs from SoundCloud's own player: "Hijos en la niebla" on the small radio of room 22, "Faro de Esperanza" with the credits of the ending
 * midnight, "Mapas Distintos y una Improbabilidad" at the terrace, and Christoph's salsa in the ending guests. The player is small, quiet at the edge and never takes the focus. Title and
 * names are shown (SoundCloud's terms). There is never more than one to be heard; the next one may be loaded meanwhile, unseen and silent.
 * Setting "Live stream" ON: the game's own music only (track), and SoundCloud is never contacted.
 * After four seconds without sound from the player it goes away, and the game's own track plays instead (state 'fallback'). Only on a telephone the
 * player stays then: many of them let the page in a frame be heard after a finger has touched it, and not before. As soon as it is heard, it is 'playing'.
 * Sent with onAction {type:'song', state, track}, track: 'mus_ours' (radio), 'mus_midnight' (credits), 'mus_terrace' (the end) or 'mus_guests':
 *   start     the player comes up: the game's music fades out. Not sent for a song with `under`
 *   playing   the player reports sound: nothing more to do, or with `under` the game's music fades out now. dance: see SONGS
 *   fallback  no sound after four seconds, or none any more in the middle of the song: the game's own track plays. The radio turns itself off instead
 *   game      Live stream is on: the game's own track plays at once, no player
 *   off       the radio is off, or the picture is left: the music of the game comes back
 */
import { t } from '../i18n.js';
import { h } from './dom.js';

/** screens: over which of them the player is seen; over the game always. seconds: how long the game's own track of the end lasts, with a breath after it.
 *  The others go on until they are turned off. under: the game's own track goes on beneath until the song is heard, and only then the player is seen;
 *  they are dancing already. again: from the beginning when it is over; the radio turns itself off then, see isOver().
 *  dance: how fast they dance to it, only in the picture. 1 is right for mus_guests, with 184 beats a minute; for the song it is its own beats a minute / 184. */
export const SONGS = {
  radio: { url: 'https://soundcloud.com/christophkny/hijos-en-la-niebla', track: 'mus_ours', screens: [] },
  credits: { url: 'https://soundcloud.com/christophkny/faro-de-esperanza', track: 'mus_midnight', screens: ['credits'] },
  end: { url: 'https://soundcloud.com/christophkny/mapas-distintos-y-una-improbabilidad', track: 'mus_terrace', screens: ['terrace'], seconds: 38 },
  guests: { url: 'https://soundcloud.com/christophkny/salsa-en-sants', track: 'mus_guests', screens: ['dialogue', 'ending', 'credits'], under: true, again: true, dance: 1 },
};
export const SONG_URL = SONGS.radio.url;
const HOME = 'https://w.soundcloud.com', PLAYER = `${HOME}/player/`;
const WAIT = 4;                      // seconds without sound before the fallback
const BROKEN = 8;                    // and so many in the middle of a song. When the line is gone the player plays on for a minute or two and then says nothing more;
                                     // when somebody pauses it, it says "pause" (tried with SoundCloud's own player, 25 December 2026)
const FADE = 2.4;                    // seconds in which a song dies away when the picture changes

const read = (data) => { try { return typeof data === 'string' ? JSON.parse(data) : data ?? {}; } catch { return {}; } };
/** SoundCloud's player reports in messages of its own. That it plays it also says when the browser keeps it silent; something is heard once it moves on. */
export const plays = (data) => { const { method, value } = read(data); return method === 'playProgress' && value?.currentPosition !== 0; };
/** The song has run to its end. */
export const finished = (data) => read(data).method === 'finish';

export const playerUrl = (url, autoplay = true) => `${PLAYER}?${new URLSearchParams({ url, auto_play: String(autoplay), hide_related: 'true',
  show_comments: 'false', show_user: 'true', show_reposts: 'false', show_teaser: 'false', visual: 'false', color: '#1f4a43' })}`;

const QUIET = 1.5;                   // seconds of silence after which a radio that was stopped in the player itself is off

/** touching(): fingers are what he plays with. ask(): the browser waits for a finger on the player before it lets anything be heard. */
export function createSong({ settings, send, touching = () => false, ask = () => {} }) {
  const off = h('button', { class: 'song-off', type: 'button', tabindex: '-1', hidden: true, onclick: () => askOff() }, 'Turn it off');
  const el = h('div', { class: 'song', hidden: true });
  let next = null;                   // a player that is loaded, unseen, for the song that comes next
  let cur = null;                    // the song that is on: {name, track, onEnd, seconds, player, heard, instead, quiet, paused, still, left}, instead: the game plays its own track,
                                     // without a player, or on a telephone with one that waits for a finger
  let going = null;                  // the player of the song before, while it dies away: {player, left}
  let over = false;                  // the song of the radio has run to its end, or has broken off

  /** One frame of SoundCloud's. It says nothing about the music until it is asked to. */
  function load(name, autoplay) {
    const frame = h('iframe', { class: 'song-frame', tabindex: '-1', title: t('Their song'), allow: 'autoplay', referrerpolicy: 'strict-origin-when-cross-origin' });
    frame.src = playerUrl(SONGS[name].url, autoplay);
    el.append(frame);
    return { name, frame, ready: false, wanted: autoplay };
  }
  const tell = ({ frame }, method, value) => frame.contentWindow?.postMessage(JSON.stringify({ method, value }), HOME);
  const drop = (player) => player?.frame.remove();
  const show = ({ frame }) => frame.classList.toggle('seen', true);
  /** Seen only once its own page has come, or one would look at an empty box while there is no internet. */
  function play(player) {
    player.wanted = true;
    if (!player.ready) return;
    if (!SONGS[player.name].under) show(player);
    tell(player, 'play');
  }

  function begin(name, onEnd = null) {
    stop();
    over = false;
    const { track, under, seconds = Infinity } = SONGS[name];
    cur = { name, track, onEnd, seconds, player: null, heard: false, instead: false, quiet: 0, paused: false, still: 0, left: seconds };
    if (settings.stream) { forget(); send({ type: 'song', state: 'game', track }); return; }
    if (next?.name !== name) forget();
    cur.player = next ?? load(name, true);
    next = null;
    cur.left = WAIT;
    el.classList.toggle('asks', false);
    play(cur.player);
    el.hidden = false;
    if (!under) send({ type: 'song', state: 'start', track });
  }
  const forget = () => { drop(next); next = null; };
  /** The radio belongs to the rules: they turn it off, and radio(false) follows. */
  const askOff = () => send({ type: 'ui', ui: { cmd: 'radio' } });
  /** Gives the music of the game back and takes the player away, at once or softly. */
  function stop(softly = false) {
    if (!cur) return;
    const { track, player, heard } = cur;
    cur = null;
    if (player && softly && heard) { drop(going?.player); going = { player, left: FADE }; } else drop(player);
    el.hidden = !going;
    send({ type: 'song', state: 'off', track });
  }
  /** Nothing is to be heard from the player: the game's own track plays, and the player goes. Only on a telephone that has not let it be heard yet it stays. */
  function silent() {
    const waits = touching() && cur.player.ready && !cur.heard;
    if (!waits) drop(cur.player);
    Object.assign(cur, { player: waits ? cur.player : null, heard: false, instead: true, left: cur.seconds });
    el.classList.toggle('asks', waits);
    if (waits) { show(cur.player); ask(); }
    el.hidden = !waits && !going;
    send({ type: 'song', state: 'fallback', track: cur.track });
  }
  const turnOff = () => { over = true; stop(); };
  function ended() {
    const done = cur?.onEnd;
    stop();
    done?.();
  }

  window.addEventListener('message', ({ source, origin, data }) => {
    const player = [cur?.player, next].find((one) => one?.frame.contentWindow === source);
    if (!player || origin !== HOME) return;
    if (read(data).method === 'ready' && !player.ready) {
      player.ready = true;
      for (const event of ['play', 'pause', 'playProgress', 'finish']) tell(player, 'addEventListener', event);
      if (player.wanted) play(player);
    }
    if (player !== cur?.player) return;
    const { again, dance } = SONGS[cur.name], { method } = read(data);
    if (method === 'pause' || method === 'play') Object.assign(cur, { paused: method === 'pause', still: 0 });
    if (method === 'playProgress') cur.quiet = 0;
    if (plays(data) && !cur.heard) { cur.heard = true; el.classList.toggle('asks', false); show(player); send({ type: 'song', state: 'playing', track: cur.track, dance }); }
    if (!finished(data)) return;
    if (again) { tell(player, 'seekTo', 0); tell(player, 'play'); } else if (cur.onEnd) ended(); else turnOff();
  });

  return {
    el,
    /** Beside the player, for the radio only: turns it off. */
    off,
    /** The radio of room 22 is switched on or off. */
    radio(on) { if (on) begin('radio'); else if (cur?.name === 'radio') stop(); },
    /** The credits of the ending midnight; onEnd when the song is over. */
    credits(onEnd) { begin('credits', onEnd); },
    /** The picture at the end: the song from SoundCloud, and the title comes when it is over. */
    end(onEnd) { begin('end', onEnd); },
    /** The salsa of the ending guests, from its first line on until the picture is left. */
    guests() { begin('guests'); },
    /** Loads the player of a song that will follow soon, silent and unseen, so that it starts at once. Nothing is loaded with Live stream on. */
    prepare(name = 'end') {
      if (settings.stream || next?.name === name) return;
      forget();
      next = load(name, false);
    },
    /** Leaves the picture or the room: whatever plays goes; softly: it dies away. */
    stop,
    forget,
    /** Live stream was switched: the player goes, or the game's own track takes its place at once. */
    setting() {
      if (settings.stream) forget();
      if (cur) begin(cur.name, cur.onEnd);
    },
    /** True once after the song of the radio has run to its end or has broken off. The music of the game is back by then, and the rules have to turn the radio off. */
    isOver() { const was = over; over = false; return was; },
    /** Counts the seconds without sound, and the length of the game's own track. */
    sync(dt) {
      const { activeElement } = document;
      if ([cur, going].some((one) => one?.player && one.player.frame === activeElement)) { activeElement.blur(); window.focus(); }    // whoever clicks on it: the keys stay with the game
      if (going) {
        going.left -= dt;
        tell(going.player, 'setVolume', Math.max(0, 100 * (going.left / FADE)));
        if (going.left <= 0) { drop(going.player); going = null; el.hidden = !cur?.player; }
      }
      off.hidden = el.hidden || !(cur?.name === 'radio' && cur.player && cur.heard);
      if (!off.hidden) off.textContent = t('Turn it off');      // in the language of now
      if (cur?.heard) {
        if (cur.paused && cur.name === 'radio' && !el.hidden && (cur.still += dt) > QUIET) { cur.still = 0; askOff(); }     // stopped in the player itself
        cur.quiet += cur.paused ? 0 : dt;
        if (cur.quiet > BROKEN) { if (cur.name === 'radio') turnOff(); else silent(); }
        return;
      }
      if (!cur || (cur.left -= dt) > 0) return;
      if (cur.player && !cur.instead) silent(); else if (cur.onEnd) ended();
    },
    /** Hidden while a screen is up that is not its own, so that the player never covers the menus. screen: its name, null for the game. */
    hide(screen) { if (cur?.player || going) el.hidden = screen !== null && !SONGS[(cur ?? going.player).name].screens.includes(screen); },
  };
}
