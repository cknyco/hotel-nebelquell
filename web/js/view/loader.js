/** Fetches pictures, depth and models, and keeps the current room and its neighbours in graphics memory. */
import { get, hurry, LATER as WHEN_THERE_IS_TIME, NOW } from '../line.js';
import { createTexture } from './gl.js';
import { ACT2_ROOMS } from '../sim/types.js';

/** Pixels exactly as stored: depth is packed in RGB, so the browser must not convert anything. */
const asStored = (blob, more) => createImageBitmap(blob, { colorSpaceConversion: 'none', premultiplyAlpha: 'none', ...more });

const AGAIN = 400, SELDOM = 3000;      // milliseconds until a picture that came but could not be read is asked for again: first, and later on

/** The picture of a room, asked for until it is there or nobody wants it any more: behind a door that waits for it, it would stay dark for good. line.js
 *  sees to a server that is asleep, this to a picture that came broken. Only a file that does not exist is given up. waiting: the file, if it is on its way. */
async function insist(url, when, isWanted, waiting) {
  for (let wait = AGAIN; ; wait = Math.min(2 * wait, SELDOM)) {
    try {
      const blob = await (waiting ?? get(url, when, isWanted));
      return blob && await asStored(blob);
    } catch (error) {
      if (error.missing) throw error;
      if (!isWanted()) return null;
    }
    waiting = null;
    await new Promise((done) => { setTimeout(done, wait); });
  }
}

/** size: a square picture is made smaller than it is, down to so many pixels. */
export async function loadBitmap(url, size = Infinity, when = NOW) {
  const blob = await get(url, when), bitmap = await asStored(blob);
  if (bitmap.width <= size) return bitmap;
  bitmap.close();
  const small = await asStored(blob, { resizeWidth: size, resizeHeight: size, resizeQuality: 'high' });
  if (small.width === size || !globalThis.OffscreenCanvas) return small;
  const sheet = new OffscreenCanvas(size, size), pen = sheet.getContext('2d');      // a browser that does not know the option
  pen.imageSmoothingQuality = 'high';
  pen.drawImage(small, 0, 0, size, size);
  small.close();
  return sheet.transferToImageBitmap();
}

export function uploadBitmap(gl, bitmap, options, format = gl.RGBA8) {
  const texture = createTexture(gl, options);
  gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
  gl.texImage2D(gl.TEXTURE_2D, 0, format, gl.RGBA, gl.UNSIGNED_BYTE, bitmap);
  bitmap.close();
  return texture;
}

/** For a room of The Night of the Masks that is not rendered yet: a grey wall far away, so that one can walk through it all the same. */
function nothingYet(url, colour) {
  console.warn(`no picture yet: ${url}`);
  const sheet = new OffscreenCanvas(1280, 720), pen = sheet.getContext('2d');
  pen.fillStyle = colour;
  pen.fillRect(0, 0, sheet.width, sheet.height);
  return sheet.transferToImageBitmap();
}

/** Views with a second picture, in bg/later and depth/later (render.py --later), and when it is shown. */
export const LATER = {
  treatment_c2: ({ doors }) => doors.treatment_baths,        // the crust has let go of the bathhouse door
  library_c1: ({ flags }) => flags.cabinet_open,             // the barometers show what was set
  spring_c1: ({ flags }) => flags.rescued,                   // the crust that held Christoph lies about in pieces
};

/** Room id -> its camera pictures. level.neighbours: see quality.js. */
export function createRoomLoader(gl, world, level) {
  const rooms = new Map();   // id -> { views, later: Map(camera -> {picture, depth}), ready, dropped }
  const files = new Map();   // url -> promise of a file that waits, for the rooms behind the doors

  /** The files of a room: [camera, folder, urls of picture and depth]. */
  const viewsOf = (id) => { const cameras = world.rooms[id].cameras.map((c) => c.id), at = (camera, folder) => [camera, folder, [`assets/bg/${folder}${id}_${camera}.webp`, `assets/depth/${folder}${id}_${camera}.png`]];
    return [...cameras.map((c) => at(c, '')), ...cameras.filter((c) => `${id}_${c}` in LATER).map((c) => at(c, 'later/'))]; };

  async function loadView(room, camera, entry, views, [pictureUrl, depthUrl], when) {
    const unpacked = (url, colour) => insist(url, when, () => !entry.dropped, files.get(url)).catch((error) => { if (!ACT2_ROOMS.includes(room)) throw error; return nothingYet(url, colour); });
    const [picture, depth] = await Promise.all([unpacked(pictureUrl, '#2b2a2c'), unpacked(depthUrl, '#ffff00')]);
    if (entry.dropped) return;
    views.set(camera, {
      picture: uploadBitmap(gl, picture, {}),
      depth: uploadBitmap(gl, depth, { filter: gl.NEAREST }),
    });
  }

  /** Whatever of these rooms still waits in the queue is needed now. */
  const now = (id) => { const urls = new Set(viewsOf(id).flatMap(([, , both]) => both)); hurry((url) => urls.has(url)); };

  /** when: see line.js; a room behind a door may wait. */
  function load(id, when = NOW) {
    if (when === NOW) now(id);
    if (rooms.has(id)) return rooms.get(id);
    const entry = { views: new Map(), later: new Map(), dropped: false };
    entry.ready = Promise.all(viewsOf(id).map(([camera, folder, urls]) => loadView(id, camera, entry, folder ? entry.later : entry.views, urls, when)));
    rooms.set(id, entry);
    return entry;
  }

  function drop(id) {
    const entry = rooms.get(id);
    entry.dropped = true;
    for (const { picture, depth } of [...entry.views.values(), ...entry.later.values()]) { gl.deleteTexture(picture); gl.deleteTexture(depth); }
    rooms.delete(id);
  }

  /** Fetches the files of these rooms and keeps them as they are, a tenth of what they need once unpacked. */
  function fetchFiles(ids) {
    const wanted = new Set(ids.flatMap(viewsOf).flatMap(([, , urls]) => urls));
    for (const url of files.keys()) if (!wanted.has(url)) files.delete(url);
    for (const url of wanted) {
      if (files.has(url)) continue;
      files.set(url, get(url, WHEN_THERE_IS_TIME));
      files.get(url).catch(() => files.delete(url));       // then it is fetched when it is needed
    }
  }

  return {
    /** Loads the room, then the rooms behind its doors, or only their files, and forgets all others. */
    async enter(id) {
      const doors = world.rooms[id].doors.map((d) => d.to).filter(Boolean), near = new Set(level.neighbours ? [id, ...doors] : [id]);
      for (const other of [...rooms.keys()]) if (!near.has(other)) drop(other);
      await load(id).ready;
      for (const other of near) load(other, WHEN_THERE_IS_TIME);
      if (!level.neighbours && rooms.has(id)) fetchFiles(doors);
    },
    /** He is opening the door to this room. */
    coming: (id) => load(id),
    view(room, camera, state) {
      const { views, later } = rooms.get(room);
      return (LATER[`${room}_${camera}`]?.(state) && later.get(camera)) || views.get(camera);
    },
    has: (room) => rooms.get(room)?.views.size === world.rooms[room].cameras.length,
  };
}
