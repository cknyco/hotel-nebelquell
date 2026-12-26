/** Their songs: "Hijos en la niebla" on the radio of room 22, "Faro de Esperanza" with the credits, "Mapas Distintos y una Improbabilidad" at the end on the terrace, and
 *  the salsa of the ending guests, beneath which the game's own goes on until it is heard. The player only with Live stream off; with it on, the game's own track and SoundCloud never contacted; the fallback after four seconds without sound;
 *  the end's song ends the picture; and the switch between the two while one plays. Title and names are shown. */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import './dom.js';
import { createSong, finished, plays, playerUrl, SONG_URL, SONGS } from '../web/js/ui/song.js';

globalThis.window ??= { addEventListener() {} };

function rig(stream, touching = false) {
  const sent = [], settings = { stream }, told = [], actions = [], { addEventListener } = window;
  let hears = () => {};
  window.addEventListener = (type, listener) => { if (type === 'message') hears = listener; };
  const song = createSong({ settings, send: (action) => { actions.push(action); sent.push([action.state, action.track]); }, touching: () => touching, ask: () => { told.push('asked'); } });
  window.addEventListener = addEventListener;
  return { sent, settings, song, told, actions,
    /** What SoundCloud's page in this frame says to the game; and what the game says to it stands in told. */
    says(frame, method, value) {
      frame.contentWindow ??= { postMessage: (text) => told.push(JSON.parse(text).method) };
      hears({ source: frame.contentWindow, origin: 'https://w.soundcloud.com', data: JSON.stringify({ method, value }) });
    } };
}
const seen = (frame) => frame.classList.contains('seen'), wait = (song, seconds) => { for (let i = 0; i < seconds * 10; i++) song.sync(0.1); };

test('the four songs are four addresses on SoundCloud, each with its own track of the game', () => {
  assert.equal(SONGS.guests.track, 'mus_guests');
  assert.match(SONGS.guests.url, /salsa-en-sants$/);
  assert.equal(SONGS.credits.track, 'mus_midnight');
  assert.match(SONGS.credits.url, /faro-de-esperanza$/);
  assert.equal(SONG_URL, SONGS.radio.url);
  assert.equal(SONGS.radio.track, 'mus_ours');
  assert.equal(SONGS.end.track, 'mus_terrace');
  assert.match(SONGS.end.url, /mapas-distintos-y-una-improbabilidad$/);
  const url = new URL(playerUrl(SONGS.end.url));
  assert.equal(url.searchParams.get('url'), SONGS.end.url);
  assert.equal(url.searchParams.get('show_user'), 'true', 'title and names are shown');
});

test('the radio: the player comes up with Live stream off, and goes again when the radio is off', () => {
  const { sent, song } = rig(false);
  song.radio(true);
  assert.deepEqual(sent, [['start', 'mus_ours']]);
  assert.equal(song.el.hidden, false);
  song.radio(false);
  assert.deepEqual(sent, [['start', 'mus_ours'], ['off', 'mus_ours']]);
  assert.equal(song.el.hidden, true);
});

test('with Live stream on, the game\'s own track plays and SoundCloud is never contacted', () => {
  const { sent, song } = rig(true);
  song.radio(true);
  song.prepare();
  song.end(() => {});
  assert.deepEqual(sent, [['game', 'mus_ours'], ['off', 'mus_ours'], ['game', 'mus_terrace']]);
  assert.equal(song.el.hidden, true);
  assert.equal(song.el.children.length, 0, 'no frame of SoundCloud');
});

test('switching Live stream while a song plays switches over at once', () => {
  const { sent, settings, song } = rig(false);
  song.radio(true);
  settings.stream = true;
  song.setting();
  assert.deepEqual(sent, [['start', 'mus_ours'], ['off', 'mus_ours'], ['game', 'mus_ours']]);
});

test('the song on the radio runs to its end: the music of the game comes back, and the rules hear once that the radio is to go off', () => {
  const { sent, song, says } = rig(false);
  song.radio(true);
  const [frame] = song.el.children;
  says(frame, 'ready');
  says(frame, 'playProgress', { currentPosition: 150 });
  for (let s = 0; s < 200; s += 5) { wait(song, 5); says(frame, 'playProgress', { currentPosition: s * 1000 }); }
  assert.deepEqual([sent.at(-1), song.isOver()], [['playing', 'mus_ours'], false]);
  says(frame, 'finish');
  assert.deepEqual([sent.at(-1), song.el.children.length, song.el.hidden], [['off', 'mus_ours'], 0, true]);
  assert.deepEqual([song.isOver(), song.isOver()], [true, false]);
  song.radio(false);
  assert.equal(sent.length, 3, 'nothing more to turn off');
});

test('the line is gone in the middle of a song: the radio turns itself off, and elsewhere the game\'s own track plays on', () => {
  const heard = (begin) => {
    const one = rig(false);
    let done = 0;
    begin(one.song, () => { done += 1; });
    const [frame] = one.song.el.children;
    one.says(frame, 'ready');
    one.says(frame, 'play');
    one.says(frame, 'playProgress', { currentPosition: 150 });
    wait(one.song, 7);
    assert.equal(one.sent.at(-1)[0], 'playing', 'a line that only stutters');
    one.says(frame, 'playProgress', { currentPosition: 300 });
    wait(one.song, 9);
    return { ...one, done: () => done };
  };
  const radio = heard((song) => song.radio(true));
  assert.deepEqual([radio.sent.at(-1), radio.song.el.children.length, radio.song.isOver()], [['off', 'mus_ours'], 0, true]);
  const end = heard((song, done) => song.end(done));
  assert.deepEqual([end.sent.at(-1), end.song.el.children.length, end.done()], [['fallback', 'mus_terrace'], 0, 0]);
  wait(end.song, 40);
  assert.equal(end.done(), 1, 'and then the title comes, as without the internet');
  const guests = heard((song) => song.guests());
  assert.deepEqual([guests.sent.at(-1), guests.song.isOver()], [['fallback', 'mus_guests'], false]);
});

test('a song that somebody pauses is not a song that broke off', () => {
  const { sent, song, says } = rig(false);
  song.radio(true);
  const [frame] = song.el.children;
  for (const method of ['ready', 'play']) says(frame, method);
  says(frame, 'playProgress', { currentPosition: 150 });
  says(frame, 'pause');
  says(frame, 'playProgress', { currentPosition: 160 });         // it reports once or twice more, as SoundCloud's own player does
  wait(song, 600);
  assert.deepEqual([sent.filter(([state]) => state).at(-1), song.isOver(), song.el.children.length], [['playing', 'mus_ours'], false, 1], 'the rules are only asked to turn the radio off');
  says(frame, 'play');
  wait(song, 9);
  assert.equal(song.isOver(), true, 'and one that does not go on afterwards is');
});

test('whoever clicks on the player does not lose the keys to it', () => {
  const { song } = rig(false), others = window.focus;
  let back = 0;
  window.focus = () => { back += 1; };
  song.radio(true);
  const [frame] = song.el.children;
  frame.blur = () => { document.activeElement = null; };
  frame.focus();
  song.sync(0.1);
  song.sync(0.1);
  window.focus = others;
  assert.deepEqual([back, document.activeElement], [1, null]);
});

test('without sound for four seconds the game\'s own track takes over, once', () => {
  const { sent, song } = rig(false);
  song.radio(true);
  for (let i = 0; i < 39; i++) song.sync(0.1);
  assert.deepEqual(sent, [['start', 'mus_ours']], 'not yet at four seconds');
  song.sync(0.2);
  song.sync(0.1);
  assert.deepEqual(sent, [['start', 'mus_ours'], ['fallback', 'mus_ours']]);
});

test('the end: the picture stays while its song plays, and the title comes when the song has finished', () => {
  const { sent, song } = rig(false);
  let done = 0;
  song.prepare();
  song.end(() => { done += 1; });
  assert.deepEqual(sent, [['start', 'mus_terrace']]);
  for (let i = 0; i < 100; i++) song.sync(0.1);
  assert.equal(done, 0, 'a playing song is not cut short by the timer');
  song.stop();
  assert.deepEqual(sent.at(-1), ['off', 'mus_terrace'], 'leaving the picture gives the music back');
});

test('the end without sound: the game\'s own track plays for its length, then the title comes', () => {
  const { sent, song } = rig(false);
  let done = 0;
  song.end(() => { done += 1; });
  for (let i = 0; i < 45; i++) song.sync(0.1);
  assert.deepEqual(sent, [['start', 'mus_terrace'], ['fallback', 'mus_terrace']]);
  for (let i = 0; i < 500; i++) song.sync(0.1);
  assert.equal(done, 1, 'once');
});

test('the player reports sound and the end of the song in its own messages', () => {
  assert.equal(plays('{"method":"playProgress","value":{"currentPosition":120}}'), true);
  assert.equal(plays({ method: 'playProgress' }), true);
  assert.equal(plays('{"method":"play","value":{"currentPosition":0}}'), false, 'it says so too when the browser lets nothing be heard');
  assert.equal(plays('{"method":"playProgress","value":{"currentPosition":0}}'), false);
  assert.equal(plays('{"method":"ready"}'), false);
  assert.equal(finished('{"method":"finish"}'), true);
  assert.equal(finished({ method: 'play' }), false);
});

test('the credits and then the end: the next player is loaded unseen while the first one plays, and only one is ever on', () => {
  const { sent, song } = rig(false), frames = () => song.el.children, names = () => frames().map((frame) => new URL(frame.src).searchParams.get('url').split('/').at(-1));
  let done = 0;
  song.prepare('credits');
  const [first] = frames();
  assert.deepEqual([names(), new URL(first.src).searchParams.get('auto_play'), song.el.hidden], [['faro-de-esperanza'], 'false', true], 'silent and unseen');
  song.credits(() => { done += 1; });
  assert.deepEqual([frames().length, frames()[0] === first, song.el.hidden], [1, true, false], 'the same player, not a second one');
  assert.equal(first.classList.contains('seen'), false, 'and no empty box while its page has not come');
  song.stop(true);
  song.prepare('end');
  assert.deepEqual(names(), ['mapas-distintos-y-una-improbabilidad']);
  song.end(() => {});
  assert.deepEqual(names(), ['mapas-distintos-y-una-improbabilidad']);
  assert.deepEqual(sent, [['start', 'mus_midnight'], ['off', 'mus_midnight'], ['start', 'mus_terrace']]);
  assert.equal(done, 0);
});

test('without the internet the credits keep the music of the game and stand until somebody goes on', () => {
  const { sent, song } = rig(false);
  let done = 0;
  song.credits(() => { done += 1; });
  for (let i = 0; i < 9000; i++) song.sync(0.1);
  assert.deepEqual([sent, song.el.children.length, song.el.hidden, done], [[['start', 'mus_midnight'], ['fallback', 'mus_midnight']], 0, true, 0]);
});

test('the salsa: loaded with the guest book, seen and alone only once it is heard; until then the band of the game plays on', () => {
  const { sent, song, says, told, actions } = rig(false);
  song.prepare('guests');
  const [frame] = song.el.children;
  assert.deepEqual([new URL(frame.src).searchParams.get('auto_play'), song.el.hidden], ['false', true], 'silent and unseen');
  says(frame, 'ready');
  song.guests();
  assert.deepEqual([sent, song.el.children.length, song.el.children[0] === frame, seen(frame), told.at(-1)], [[], 1, true, false, 'play'], 'nothing falls silent yet');
  says(frame, 'playProgress', { currentPosition: 0 });
  assert.deepEqual(sent, []);
  says(frame, 'playProgress', { currentPosition: 150 });
  assert.deepEqual([sent, seen(frame), actions[0].dance], [[['playing', 'mus_guests']], true, SONGS.guests.dance]);
  for (let s = 0; s < 20; s += 5) { wait(song, 5); says(frame, 'playProgress', { currentPosition: 1000 * s + 200 }); }
  says(frame, 'finish');
  assert.deepEqual([told.slice(-2), sent.length], [['seekTo', 'play'], 1], 'they dance until somebody goes home');
  for (const [screen, hidden] of [['dialogue', false], ['ending', false], ['credits', false], ['settings', true], [null, false]]) {
    song.hide(screen);
    assert.equal(song.el.hidden, hidden, screen);
  }
  song.stop();
  assert.deepEqual([sent.at(-1), song.el.children.length, song.el.hidden], [['off', 'mus_guests'], 0, true]);
});

test('the salsa as long as it is not public: its page comes, says ready or that there is nothing, and is never seen', () => {
  for (const words of [[], ['ready'], ['ready', 'error']]) {
    const { sent, song, says, actions } = rig(false);
    song.prepare('guests');
    const [frame] = song.el.children;
    song.guests();
    for (const word of words) says(frame, word);
    wait(song, 3.8);
    assert.deepEqual([sent, seen(frame)], [[], false]);
    wait(song, 0.4);
    assert.deepEqual([sent, song.el.children.length, song.el.hidden, actions[0].dance], [[['fallback', 'mus_guests']], 0, true, undefined]);
    wait(song, 600);
    assert.equal(sent.length, 1, 'and the band of the game plays on');
  }
});

test('the salsa with Live stream on: the band of the game at once, and SoundCloud is never contacted', () => {
  const { sent, song } = rig(true);
  song.prepare('guests');
  song.guests();
  wait(song, 10);
  assert.deepEqual([sent, song.el.children.length, song.el.hidden], [[['game', 'mus_guests']], 0, true]);
});

test('the radio can be turned off beside the player, and goes off by itself when the song was stopped in the player', () => {
  const { song, says, actions } = rig(false), asked = () => actions.filter(({ type }) => type === 'ui').length;
  song.radio(true);
  const [frame] = song.el.children, { off } = song;
  assert.equal(off.hidden, true, 'nothing to turn off before it is heard');
  says(frame, 'ready');
  says(frame, 'playProgress', { currentPosition: 200 });
  song.sync(0.1);
  assert.equal(off.hidden, false);
  off.click();
  assert.deepEqual(actions.at(-1), { type: 'ui', ui: { cmd: 'radio' } });
  says(frame, 'pause');
  wait(song, 1);
  says(frame, 'play');                       // SoundCloud's own player says so when it goes on
  says(frame, 'playProgress', { currentPosition: 400 });
  wait(song, 3);
  assert.equal(asked(), 1, 'a short pause is no end');
  says(frame, 'pause');
  wait(song, 2);
  assert.equal(asked(), 2);
  song.radio(false);
  song.sync(0.1);
  assert.deepEqual([song.el.hidden, off.hidden, song.el.children.length], [true, true, 0]);
});

test('on a telephone that keeps the player silent its play button stays, the game plays its own track, and one touch in the player changes that', () => {
  const { sent, song, says, told } = rig(false, true), frame = () => song.el.children[0], asks = () => song.el.classList.contains('asks');
  let done = 0;
  song.end(() => { done += 1; });
  says(frame(), 'ready');
  says(frame(), 'play');                                   // it says so, but nothing is heard
  wait(song, 4.2);
  assert.deepEqual([sent, asks(), song.el.hidden, told.at(-1)], [[['start', 'mus_terrace'], ['fallback', 'mus_terrace']], true, false, 'asked']);
  says(frame(), 'playProgress', { currentPosition: 300 });
  assert.deepEqual([sent.at(-1), asks(), seen(frame())], [['playing', 'mus_terrace'], false, true]);
  for (let s = 0; s < 60; s += 5) { wait(song, 5); says(frame(), 'playProgress', { currentPosition: s * 1000 + 400 }); }
  assert.equal(done, 0, 'the length of the game\'s own track counts no more');
  says(frame(), 'finish');
  assert.equal(done, 1);
});

test('on a telephone, too, the end comes by itself if nobody touches the player, and without the internet no button is shown', () => {
  const touched = rig(false, true), alone = rig(false, true);
  let done = 0;
  touched.song.end(() => { done += 1; });
  touched.says(touched.song.el.children[0], 'ready');
  wait(touched.song, 4.2);
  wait(touched.song, SONGS.end.seconds + 1);
  assert.equal(done, 1);
  alone.song.credits(() => {});
  wait(alone.song, 5);
  assert.deepEqual([alone.song.el.children.length, alone.song.el.hidden, alone.sent.at(-1)], [0, true, ['fallback', 'mus_midnight']]);
});
