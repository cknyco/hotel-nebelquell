/**
 * The order on the line, for pictures, figures and sounds. What is needed now is fetched at once. The rest stands in a queue and goes, a few files
 * at a time, while nothing more urgent is on its way: so the first room is there before the music under it, and both before the last room's sounds.
 *
 *   get(url)                   a file, as a Blob, now
 *   get(url, SOON or LATER)    the same, when there is time
 *   hurry((url) => ...)        these are needed now after all
 *
 * A line that is gone comes back, and a server or a Mac that slept for a moment wakes up: a file is asked for again until it is there, or until nobody
 * wants it any more (`wanted`, asked before every try); then it is null. Only a file that the server does not have is an error.
 */
export const NOW = 0, SOON = 1, LATER = 2;
const PATIENCE = [400, 800, 1600, 3000]; // milliseconds between two tries; the last one again and again
const TOGETHER = 6;                      // files from the queue at the same time
const queues = [null, new Map(), new Map()];      // SOON and LATER: url -> start(rank), oldest first
const busy = [0, 0, 0];                  // files on their way, by rank

/** The bytes come as an array and not with response.blob(): Chrome keeps such blobs until it tidies up, and with its developer tools open for as long as
 *  the page lives. With two gigabytes of them, after some twenty nights without a reload, a private window gets no picture any more. */
async function bring(url, priority, wanted) {
  for (let i = 0; wanted(); i++) {
    try {
      const response = await fetch(url, { priority });
      if (response.ok) return new Blob([await response.arrayBuffer()]);
      if (response.status === 404) throw Object.assign(new Error(`404 ${url}`), { missing: true });
    } catch (error) { if (error.missing) throw error; }
    await new Promise((resolve) => setTimeout(resolve, PATIENCE[Math.min(i, PATIENCE.length - 1)]));
  }
  return null;
}

function next() {
  for (const rank of [SOON, LATER]) {
    if (busy.slice(0, rank).some(Boolean)) return;
    while (busy[rank] < TOGETHER && queues[rank].size) queues[rank].values().next().value(rank);
  }
}

export function get(url, when = NOW, wanted = () => true) {
  return new Promise((resolve, reject) => {
    const start = (rank) => {
      queues[when]?.delete(url);
      busy[rank]++;
      bring(url, ['high', 'auto', 'low'][rank], wanted).then(resolve, reject).finally(() => { busy[rank]--; next(); });
    };
    if (when === NOW) return start(NOW);
    queues[when].set(url, start);
    next();
  });
}

export function hurry(wanted) {
  for (const queue of [queues[SOON], queues[LATER]]) for (const [url, start] of [...queue]) if (wanted(url)) start(NOW);
}
