/** Sound in the browser: buses, one-shots placed by the active camera, and looping music and room beds that cross-fade. */
import { get, hurry, LATER, NOW, SOON } from './line.js';
import { pan } from './view/camera.js';
import { clamp } from './view/math.js';

const VOLUME = { music: 'music', ambience: 'ambience', radio: 'music', sfx: 'effects', ui: 'effects' };   // bus -> its setting
const MUFFLED = 0.35;            // gain of the stalker's bell below which it sounds as if through walls
const HEARD_WIDE = 7;            // metres from Jhon at which a sound has lost half its strength
const AGAIN = 1000;              // milliseconds until a loop that did not come is asked for again
const ALWAYS_READY = 'mus_chase';   // other loops are decoded when needed and dropped afterwards: each takes about 30 MB
const FADE = { music: 2.2, ambience: 1.2, mus_chase: 0.35, mus_guilty: 0.35, mus_guests: 0.5, mus_dead: 0.6, mus_terrace: 0.05, radio: 0.5 };
/** The introduction: seconds in which one page's mix turns into the next, dies away before the bell, and makes room for the game. */
const STORY = { turn: 3, still: 0.94, leave: 0.42 }, isStory = (name) => name?.startsWith('mus_intro') ?? false;

/** Folders with an index.json of their own: the introduction, Olivia, and the house once the case is solved. */
const FOLDERS = ['', 'intro/', 'olivia/', 'asleep/'];
/** Once the case is solved, what the rules ask for -> what is heard: nothing in the house is after him any more. Rooms that were kind before stay as they are. */
const ASLEEP = { mus_hall: 'mus_asleep', mus_dread: 'mus_asleep', mus_depths: 'mus_asleep', mus_spring: 'mus_asleep', mus_upstairs: 'mus_asleep',
  mus_ball: 'mus_asleep', mus_finale: 'mus_homeward' };
/** Sounds for which the music holds its breath, for so many seconds. */
const HUSH = { clock_wrong: 2.5, clock_right: 14, all_rest: 6.2, glocke_hum: 8.6 };
/** The small radio of room 22 plays their own melody: a speaker as wide as a hand, in Hz. */
const RADIO = 'mus_ours', SPEAKER = { from: 280, to: 3600, loudest: 1250 };
/** What is left of the game's sound while their song is on, by the states of ui/song.js: with SoundCloud's player nothing, with the melody the room round the radio. */
const BESIDE = { start: { music: 0, ambience: 0 }, playing: { music: 0, ambience: 0 }, fallback: { music: 0, ambience: 0.8 }, off: { music: 1, ambience: 1 } };

/** rate: see quality.js; with one, music and wind take less room, and a short sound is only decoded when it is heard for the first time. */
export async function createAudio(settings, { rate = null } = {}, base = 'assets/audio/') {
  /** name -> {loop, gain, bus, files: versions of the same sound, loopStart, loopEnd}; see src/audio.py. In the introduction's own
   * list every page names the same files, the layers of one waltz, and `gains` says how loud each of them is there. */
  const index = Object.assign({}, ...await Promise.all(FOLDERS.map(async (folder) => (await fetch(`${base}${folder}index.json`)).json())));
  const context = new AudioContext();
  const master = new GainNode(context), limiter = new DynamicsCompressorNode(context, { threshold: -8, ratio: 8, attack: 0.002, release: 0.15 });
  master.connect(limiter).connect(context.destination);
  const buses = Object.fromEntries(Object.keys(VOLUME).map((name) => [name, new GainNode(context)]));
  const breath = new GainNode(context);              // 0 while the music holds it
  const beside = { music: new GainNode(context), ambience: new GainNode(context) };      // see BESIDE
  const speaker = new StereoPannerNode(context), [low, middle, high] = [['highpass', SPEAKER.from], ['peaking', SPEAKER.loudest], ['lowpass', SPEAKER.to]]
    .map(([type, frequency]) => new BiquadFilterNode(context, { type, frequency, gain: 5 }));
  buses.music.connect(breath).connect(beside.music).connect(master);
  buses.ambience.connect(beside.ambience).connect(master);
  buses.radio.connect(low).connect(middle).connect(high).connect(speaker).connect(master);
  for (const name of ['sfx', 'ui']) buses[name].connect(master);

  const buffers = new Map();     // file -> promise of its samples
  const waiting = new Map();     // file -> promise of what is in it, for the short sounds
  const small = rate && new OfflineAudioContext(2, 1, rate), short = new Set(Object.values(index).filter(({ bus }) => bus === 'sfx' || bus === 'ui').flatMap(({ files }) => files));
  const fetched = (file, when) => get(base + file, when).then((blob) => blob.arrayBuffer());
  /** when: see line.js. What cannot be had or read is asked for again the next time. */
  function load(file, when = NOW) {
    if (when === NOW) hurry((url) => url === base + file);
    if (!buffers.has(file)) {
      buffers.set(file, (waiting.get(file) ?? fetched(file, when)).then((b) => (small && !short.has(file) ? small : context).decodeAudioData(b))
        .catch((error) => { buffers.delete(file); throw error; }));
      waiting.delete(file);
    }
    return buffers.get(file);
  }
  const ready = (file) => load(file, LATER).catch(() => {});
  for (const file of short) if (small) waiting.set(file, fetched(file, LATER)); else ready(file);
  for (const file of waiting.values()) file.catch(() => {});
  index[ALWAYS_READY].files.forEach(ready);

  function setVolumes() {
    const now = context.currentTime;
    master.gain.setTargetAtTime(settings.master ** 2, now, 0.03);
    for (const [bus, setting] of Object.entries(VOLUME)) buses[bus].gain.setTargetAtTime(settings[setting] ** 2, now, 0.03);
  }

  /** {name, level, story, files, layers: [{gain, source}], under}; most loops have one layer. under: what is still heard until this one has come. */
  const playing = { music: null, ambience: null, radio: null };
  let bell = null;                                   // the blow at the end of the introduction, while it rings

  /** Cross-fades a bus to another loop; null fades to silence. level: 0..1, how loud; it may change while the loop goes on. A piece that is no
   *  loop in the index (mus_terrace) is played once, from its first note to its last. */
  async function loop(bus, name, level = 1) {
    const asked = playing[bus], story = isStory(name), seconds = FADE[name] ?? FADE[bus];
    if (bus === 'music') bell = fadeOut(bell, STORY.leave);
    if (asked?.name === name) return blend(Object.assign(asked, { level }), seconds);
    if (asked?.story && (story || !name)) return blend(Object.assign(asked, { name, level }), name ? STORY.turn : STORY.still);   // silent on the last page, but it runs on: who turns back hears it go on
    const { files = [], loop: again, loopStart = 0, loopEnd = 0 } = index[name] ?? {}, old = asked?.under ?? asked, next = playing[bus] = { name, level, story, files, under: old };
    if (name) {
      const when = story ? SOON : NOW;                                // six long layers: the first room goes before them
      let samples = null;
      while (!(samples = await Promise.all(files.map((file) => load(file, when))).catch(() => null)) && playing[bus] === next) await new Promise((done) => { setTimeout(done, AGAIN); });
      if (playing[bus] !== next) return forget(next);                 // another one is asked for by now, and sees to what is still heard
      const start = context.currentTime + 0.03;                       // one moment for all layers, or they would drift apart
      next.layers = samples.map((buffer) => {
        const gain = new GainNode(context, { gain: 0 }), source = new AudioBufferSourceNode(context, { buffer, loop: again, loopStart, loopEnd });
        source.connect(gain).connect(buses[bus]);
        source.start(start, loopStart);
        return { gain, source };
      });
      blend(next, seconds);
    }
    next.under = null;
    fadeOut(old, old?.story ? STORY.leave : seconds);
  }
  function blend({ name, level, layers }, seconds) {
    const { gain = 0, gains = [] } = index[name] ?? {};
    layers?.forEach((layer, i) => layer.gain.gain.setTargetAtTime((gains[i] ?? gain) * level, context.currentTime, seconds / 3));
  }
  /** Down 35 dB in `seconds`, and off after twice as long. */
  function fadeOut(old, seconds) {
    for (const { gain, source } of old?.layers ?? []) {
      gain.gain.setTargetAtTime(0, context.currentTime, seconds / 4);
      source.stop(context.currentTime + seconds * 2);
    }
    if (old?.layers) forget(old);
    return null;
  }
  const forget = ({ files }) => files.forEach((file) => file !== index[ALWAYS_READY].files[0] && buffers.delete(file));

  let wanted = { track: null, level: 1 }, solved = false;       // what the game asked for last, and whether the house is asleep
  const heard = (track) => (solved && ASLEEP[track]) || track;
  function music(track, level = 1) {
    wanted = { track, level };
    return loop('music', heard(track), level);
  }
  function asleep(on) {
    solved = on;
    if (playing.music && playing.music.name !== heard(wanted.track)) loop('music', heard(wanted.track), wanted.level);
  }
  /** The music falls silent for so long and comes back in the middle of its tune, as if somebody had shut a door. */
  function hush(seconds) {
    const now = context.currentTime;
    breath.gain.cancelScheduledValues(now);
    breath.gain.setTargetAtTime(0, now, 0.12);
    breath.gain.setTargetAtTime(1, now + seconds, 0.2);
  }

  /** Left or right in the picture, and how much of a sound from there reaches Jhon. */
  const placed = ({ pos, camera, player }) => ({ side: clamp(pan(camera, pos) * 1.1, -0.85, 0.85),
    near: 1 / (1 + (Math.hypot(pos[0] - player.pos[0], pos[1] - player.pos[1]) / HEARD_WIDE) ** 2) });

  /** Their song on the radio of room 22. state: that of ui/song.js, 'start' | 'playing' while SoundCloud's player is heard: the game falls silent;
   *  'fallback': the radio itself plays their melody, from where it stands; 'off': everything comes back. at: {pos, camera, player} of the radio;
   *  call it again with the same state when the camera has changed. */
  function song(state, at) {
    const now = context.currentTime, on = state === 'fallback', { side, near } = on && at?.pos ? placed(at) : { side: 0, near: 1 };
    for (const [bus, share] of Object.entries(BESIDE[state])) beside[bus].gain.setTargetAtTime(share, now, state === 'off' ? 0.8 : 0.35);
    if (on) speaker.pan.setTargetAtTime(side, now, 0.03);
    loop('radio', on ? RADIO : null, near);
  }

  /** One sound. at: {pos, camera, player} places it left or right of the picture and dims it with distance from Jhon. */
  async function play(name, { gain = 1, pos = null, camera, player } = {}) {
    if (HUSH[name]) hush(HUSH[name]);
    if (name === 'clock_right') asleep(true);         // from its first stroke on
    const { bus, gain: level, files } = index[name], buffer = await load(files[Math.floor(Math.random() * files.length)]);
    const source = new AudioBufferSourceNode(context, { buffer, playbackRate: /^(step|hit)_/.test(name) ? 0.95 + Math.random() * 0.1 : 1 });
    const volume = new GainNode(context, { gain: gain * level });
    const place = new StereoPannerNode(context);     // in the middle too: it takes 3 dB off a mono sound, as the levels expect
    if (pos) {
      const { side, near } = placed({ pos, camera, player });
      volume.gain.value *= near;
      place.pan.value = side;
    }
    let last = source.connect(volume).connect(place);
    if (name === 'glocke_toll' && gain < MUFFLED) last = last.connect(new BiquadFilterNode(context, { type: 'lowpass', frequency: 300 + 2400 * gain / MUFFLED }));
    last.connect(buses[bus]);
    if (name === 'intro_toll') bell = { files: [], layers: [{ gain: volume, source }] };
    source.start();
  }

  setVolumes();
  return {
    context, play, setVolumes, music, song,
    /** Whether the case of this night is solved; a night that is taken up again has to say it before its music. */
    asleep,
    ambience: (bed) => loop('ambience', bed),
    /** Browsers only start sound after a key or click. */
    wake: () => context.resume(),
    sleep: () => context.suspend(),
  };
}
