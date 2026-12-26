/**
 * The way home, outside: one land from the snow to the sea, seen from a train. What is far away hardly moves, what is near flies past, because
 * everything has a place on the ground and is drawn as large as it looks from there: k is 1 as near as the window and 0 on the horizon.
 * drawLand(c, t, still) paints the 1600 x 1000 picture after t seconds. still: nothing that flies past, for the calm picture.
 */
import { seeded } from './art.js';
import { clamp, css, ease, height, light, mile, mix, rgb, sun, way, X } from './journey.js';
import { bench, block, bush, chalet, church, column, cypress, family, fill, fir, firInSnow, masia, palm, pine, pole, poplar, post, round, sail, steamer, tub } from './trainthings.js';

const HORIZON = 440, MIDDLE = 800, LEFT = 96, RIGHT = 1504;
const FAR = 0.34;                    // ground that is farther away than this turns as fast as this, or one would see two lands at once
const WIRE = 0.93, POLES = 2300;     // how near the poles are, and the way from one to the next

/** Everything with a foot on the ground: [draw, X, k, a number of its own, one more thing for draw, lift], the far ones first. */
const things = (() => {
  const rnd = seeded(26), out = [], put = (draw, x, k, more) => out.push([draw, x, k, rnd(), more]);
  const sow = (draw, from, to, step, near, far, more) => { for (let x = from; x < to; x += step * (0.5 + rnd())) put(draw, x, mix(far, near, rnd() ** 1.4), more); };
  sow(firInSnow, -3400, 5700, 620, 0.5, 0.2);
  for (const [x, k] of [[-300, 0.86], [1900, 0.8], [2300, 0.92], [4700, 0.84], [6000, 0.8]]) put(firInSnow, x, k);
  put(chalet, 2850, 0.23, true);
  for (let x = -1500; x < 5400; x += 330) put(post, x, 0.72, true);
  put(church, 7250, 0.28);
  for (const [x, k] of [[5900, 0.25], [6350, 0.3], [6800, 0.26], [8000, 0.25], [8350, 0.29], [8900, 0.25], [6550, 0.35], [7700, 0.36]]) put(chalet, x, k, true);
  sow(fir, 5600, 6700, 420, 0.42, 0.3);
  sow(fir, 6800, 9000, 1100, 0.44, 0.36);
  sow(poplar, 6200, 9300, 1500, 0.36, 0.3);
  put(steamer, 10750, 0.17);
  put(sail, 9500, 0.12);
  sow(bush, 8700, 12000, 900, 0.9, 0.78);
  sow(poplar, 11900, 12900, 260, 0.42, 0.34);
  sow(round, 12300, 18200, 700, 0.38, 0.24);
  put(masia, 15300, 0.29);
  for (const [x, k] of [[14480, 0.29], [14640, 0.3], [15950, 0.28], [16100, 0.29], [16260, 0.3], [17300, 0.33], [17480, 0.34]]) put(cypress, x, k);
  for (const [x, k] of [[19300, 0.1], [21300, 0.15], [22100, 0.075], [22900, 0.11], [25100, 0.09]]) put(sail, x, k);
  put(pine, 18500, 0.5);
  put(pine, 20300, 0.66);
  put(palm, 23000, 0.72);
  put(palm, 23700, 0.6);
  put(pine, 24300, 0.5);
  sow(bush, 17900, 20600, 700, 0.92, 0.8);
  sow(bush, 22600, 24600, 800, 0.94, 0.84);
  put(family, X.end - 2010, 0.2);
  for (const x of [-2950, -2560, -1130]) put(block, X.end + x, 0.21 + rnd() * 0.03, true);
  for (let x = X.end + 420; x < X.end + 6400; x += 610) put(block, x, 0.205 + rnd() * 0.04);
  for (const n of [-2, -1, 1, 2, 3]) out.push([column, X.end + n * 887, 0.62, 0]);
  out.push([bench, X.end - 330, 0.7, 0], [tub, X.end - 640, 0.7, 0], [tub, X.end + 1010, 0.7, 0], [bench, X.end - 1700, 0.7, 0]);
  return out.sort((a, b) => a[2] - b[2]);
})();
const ON_PLATFORM = new Set([column, bench, tub]), ON_WATER = new Set([sail, steamer]);

/** Mountains as the introduction draws them: [x, height, left, right], the ragged edge of the light beside them. */
const range = (list, seed) => {
  const rnd = seeded(seed);
  return list.map(([x, up, left, right]) => {
    const edge = Array.from({ length: 7 }, (_, i) => { const u = (i + 1) / 7; return [x + (i % 2 ? -0.6 : 1) * (10 + rnd() * 24) * u - left * 0.12 * u, -up + up * u * 0.86]; }).reverse();
    return { dark: new Path2D(`M${x - left} 0L${x} ${-up}L${x + right} 0z`), lit: new Path2D(`M${x} ${-up}L${x + right * 0.5} ${-up * 0.53}L${x + right * 0.86} 0L${edge.map((p) => p.map((n) => n.toFixed(0)).join(' ')).join('L')}z`) };
  });
};
const ALPS = range([[130, 250, 260, 250], [420, 320, 300, 280], [770, 262, 260, 270], [1090, 350, 330, 330], [1450, 270, 280, 260], [1760, 330, 300, 300], [2060, 240, 260, 260]], 5);
const FOOTHILLS = range([[-40, 190, 260, 250], [300, 150, 240, 230], [640, 210, 280, 270], [980, 160, 250, 240], [1300, 200, 280, 270], [1660, 150, 240, 250], [1980, 210, 280, 270], [2320, 170, 260, 250]], 8);

/** Three rows of hills one behind the other: how fast they pass, how high they are, when they are there. They end in a cape where the sea begins. */
const HILLS = [
  { k: 0.07, up: 74, wave: 0.0036, color: ['#7f9db4', '#7fa08e', '#a59a86'], seed: 1.3, base: 452 },
  { k: 0.12, up: 60, wave: 0.0051, color: ['#a9bccb', '#6b9a70', '#8f8a62'], seed: 4.1, base: 470 },
  { k: 0.2, up: 40, wave: 0.0072, color: ['#d3dde6', '#7fae66', '#a09a58'], seed: 2.2, base: 496 },
];
const STARS = (() => { const rnd = seeded(3); return Array.from({ length: 70 }, () => [LEFT + rnd() * 1408, 80 + rnd() * 230, 0.7 + rnd() * 1.4]); })();
const FLAKES = (() => { const rnd = seeded(12); return Array.from({ length: 90 }, () => [rnd(), rnd(), 0.35 + rnd() ** 2 * 1.1]); })();
const CLOUDS = [[260, 190, 1.2], [1180, 150, 1.5], [1900, 230, 1], [2500, 170, 1.4], [760, 262, 0.8], [3100, 215, 1.2]];
const CLOUD = new Path2D('M-190 0q-26 0-26-17t28-17h70q8-26 44-26t48 22q14-11 34-11t30 19h110q30 0 30 15t-28 15z');

export function drawLand(c, t, still = false) {
  const S = way(t), m = mile(t), hour = light(m), [top, high, low, edge] = hour.sky, day = ease(3, 5, m), eye = height(m);
  /** A colour in the light of the hour, and paler the farther away it is. */
  const lit = (k, haze = 0.5) => { const pale = haze * (1 - Math.min(k, 1)) ** 2; return (hex) => css(rgb(hex).map((v, i) => mix(Math.min(255, v * hour.on[i]), low[i], pale))); };
  const at = (x, k) => MIDDLE + (x - S) * k;
  /** Where ground that begins at X ends in the picture, at the height that belongs to k. */
  const border = (x, k) => at(x, Math.max(k, FAR));
  /** A field from X a to b, from far k0 to near k1, with a shore that is never straight. */
  function field(color, a, b, k0, k1, rough = 0) {
    const side = (x, up) => Array.from({ length: 9 }, (_, i) => { const u = up ? i / 8 : 1 - i / 8, k = mix(k0, k1, u ** 1.7); return [clamp(border(x + Math.sin(u * 9 + x) * rough, k), -900, 2500), HORIZON + eye * k]; });
    c.beginPath();
    [...side(a, true), ...side(b, false)].forEach(([px, py], i) => (i ? c.lineTo(px, py) : c.moveTo(px, py)));
    c.fillStyle = color;
    c.fill();
  }

  // the sky
  const sky = c.createLinearGradient(0, 60, 0, HORIZON + 30);
  [[0, top], [0.42, high], [0.8, low], [1, edge]].forEach(([u, color]) => sky.addColorStop(u, css(color)));
  c.fillStyle = sky;
  c.fillRect(0, 0, 1600, 1000);
  const night = 1 - ease(0.3, 2.2, m);
  if (night > 0) { c.fillStyle = css([236, 240, 250], night * 0.85); for (const [x, y, r] of STARS) c.fillRect(x, y, r * 1.6, r * 1.6); }
  const disc = sun(m), warm = css([255, 236, 196]);
  for (const [r, alpha] of [[2.6, 0.1], [1.7, 0.16], [1, 1]]) { c.globalAlpha = alpha; c.fillStyle = warm; c.beginPath(); c.arc(disc.x, disc.y, disc.r * r, 0, 7); c.fill(); }
  c.globalAlpha = 1;
  for (const [x, y, size] of CLOUDS) {
    c.save();
    c.translate(((x - S * 0.018 + 4000) % 3300) - 200, y);
    c.scale(size * 1.25, size * 0.62);
    c.fillStyle = css(edge.map((v, i) => mix(v, 255 * hour.on[i], 0.35)), 0.42 + 0.2 * day);
    c.fill(CLOUD);
    c.restore();
  }

  // the mountains stay behind, sink, and go pale
  const alps = (list, speed, sink, dark, bright, pale) => {
    if (sink >= 1) return;
    c.save();
    c.translate(-S * speed, HORIZON + 26 + sink * 330);
    for (const one of list) { c.fillStyle = css(rgb(dark).map((v, i) => mix(v * hour.on[i], low[i], pale))); c.fill(one.dark); c.fillStyle = css(rgb(bright).map((v, i) => mix(Math.min(255, v * hour.on[i] ** 0.6), edge[i], pale * 0.8 + 0.42 * (1 - day)))); c.fill(one.lit); }
    c.restore();
  };
  alps(ALPS, 0.016, ease(5.6, 9.6, m), '#5a7d99', '#f4f6f4', 0.3 + 0.4 * ease(4, 8, m));
  alps(FOOTHILLS, 0.036, ease(3.4, 6.6, m), '#466a80', '#c3d5de', 0.14 + 0.3 * ease(3, 6, m));

  // the ground as far as the horizon, then the hills on it, then the ground beside the line
  const seaAt = border(X.sea, 0), snow = 1 - ease(2.4, 4, m);
  const far = lit(0.2, 0.3), sea = c.createLinearGradient(0, HORIZON, 0, 630);
  sea.addColorStop(0, css(low.map((v, i) => mix(v, [60, 130, 165][i], 0.36 - 0.1 * ease(9, 12, m)))));
  sea.addColorStop(0.3, css([46, 118, 150].map((v, i) => mix(v * hour.on[i] ** 0.5, low[i], 0.16))));
  sea.addColorStop(1, css([28, 82, 116].map((v, i) => v * hour.on[i] ** 0.5)));
  field(far(snow > 0.02 ? '#dbe5ee' : '#93b873'), -90000, 90000, 0, 1.2);
  if (m > 7.4) field(far('#94bb6c'), X.vines - 60, 90000, 0, 1.2, 200);
  const shore = [border(X.lake, 0), border(X.vines, 0)];
  for (const { k, up, wave, color, seed, base } of HILLS) {
    const [winter, green, dry] = color.map(rgb), blend = winter.map((v, i) => mix(mix(green[i], v, snow), dry[i], ease(8, 10, m)));
    c.beginPath();
    c.moveTo(LEFT - 20, base + 60);
    for (let x = LEFT - 20; x <= RIGHT + 24; x += 22) {
      const w = (x - MIDDLE) + S * k, bump = 0.5 + 0.28 * Math.sin(w * wave + seed) + 0.22 * Math.sin(w * wave * 2.3 + seed * 3);
      const dry = k < 0.15 ? 1 : 1 - ease(-260, 20, x - shore[0]) * (1 - ease(-20, 260, x - shore[1]));
      c.lineTo(x, base + 10 - up * bump * ease(-60, 420, seaAt - x) * dry * (1 + 0.5 * snow) + (seaAt < x + 30 ? 80 : 0));
    }
    c.lineTo(RIGHT + 24, base + 60);
    c.closePath();
    c.fillStyle = css(blend.map((v, i) => mix(Math.min(255, v * hour.on[i]), low[i], 0.46 - k * 1.6)));
    c.fill();
  }
  const lake = c.createLinearGradient(0, 462, 0, 640);
  lake.addColorStop(0, css(low.map((v, i) => mix(v, [150, 205, 210][i], 0.5))));
  lake.addColorStop(1, css([58, 138, 156].map((v, i) => v * hour.on[i])));
  if (m > 2.6 && m < 8.6) {
    field(lake, X.lake, X.vines, 22 / eye, 0.62, 240);
    for (let i = 0; i < 26; i++) {                                                            // light on the water, and the mountains upside down in it
      const y = 474 + (i * 37) % 118, x = border(X.lake + 260 + ((i * 677) % 3000), (y - HORIZON) / eye);
      c.fillStyle = css([240, 250, 246], 0.32);
      c.fillRect(x, y, 26 + (y - 460) * 0.7, 2.4);
    }
  }
  if (m > 7.6) {
    field(sea, X.sea, 90000, 0, 0.62, 160);
    const glow = ease(8.4, 10.6, m), spark = still ? 0 : t;
    for (let i = 0; i < 150; i++) {                                                           // the way of the sun across the sea
      const u = (i / 150) ** 1.3, y = HORIZON + 2 + u * 176, wide = 20 + u * 170, twinkle = 0.5 + 0.5 * Math.sin(i * 2.4 + spark * (3 + i % 4));
      const x = disc.x + Math.sin(i * 12.9) * wide * 0.7;
      if (x < seaAt) continue;
      c.fillStyle = css([255, 222, 150], glow * (0.2 + 0.7 * twinkle) * (1 - u * 0.4));
      c.fillRect(x - (8 + u * 40) * twinkle, y, (16 + u * 80) * twinkle, 2 + u * 3.6);
    }
  }
  const bloom = c.createLinearGradient(0, HORIZON - 70, 0, HORIZON + 50);
  [[0, 0], [0.58, 0.55], [1, 0]].forEach(([u, alpha]) => bloom.addColorStop(u, css(edge, alpha)));
  c.fillStyle = bloom;
  c.fillRect(0, HORIZON - 70, 1600, 120);

  const near = lit(0.8, 0.2);
  field(near('#e6edf3'), -90000, X.thaw, 0.2, 1.2, 260);
  if (m > 1.4 && m < 6) {
    field(near('#9db183'), X.thaw, X.lake + 300, 0.24, 1.2, 320);
    for (let i = 0; i < 16; i++) { const x = X.thaw + 60 + i * 170 + (i % 3) * 90, k = 0.28 + ((i * 7) % 11) / 14; patch(c, near('#f1f5f7'), border(x, k), HORIZON + eye * k, 420 * k * (1 - i / 20)); }
    c.lineCap = 'round';
    c.strokeStyle = css(edge, 0.9);                                                           // the river in the valley
    c.lineWidth = 15;
    c.beginPath();
    for (let i = 0; i <= 12; i++) c.lineTo(border(6900 + Math.sin(i * 0.9) * 700, 0.2 + i * 0.05), HORIZON + eye * (0.2 + i * 0.05));
    c.stroke();
  }
  if (m > 2.6 && m < 8.6) { field(near('#c9b98a'), X.lake - 200, X.vines + 200, 0.6, 0.68, 120); field(near('#7fa560'), X.lake - 300, X.vines + 300, 0.67, 1.2, 120); }
  if (m > 4.6) vines(c, { at, near, eye, S });
  if (m > 7.6) field(near('#f3e2bb'), X.sea - 500, 90000, 0.585, 0.64, 130);
  if (m > 7.6) field(near('#cfa56c'), X.sea - 700, 90000, 0.63, 1.2, 160);
  if (m > 9) field(near('#8d6a58'), X.end - 3300, 90000, 0.13, 0.7, 60);

  // whatever stands there
  const paints = new Map(), paintFor = (k) => { const key = Math.round(k * 25) / 25; if (!paints.has(key)) paints.set(key, lit(key)); return paints.get(key); };
  let paved = false;
  for (const [draw, x, k, turn, more] of things) {
    const onPlatform = ON_PLATFORM.has(draw);
    if (onPlatform && !paved) { paved = true; platform(c, { at, lit, hour, edge }); }
    const px = at(x, k), reach = 1500 * k + 60;
    if (px < LEFT - reach || px > RIGHT + reach || (still && k > 0.72 && !onPlatform)) continue;
    c.save();
    c.translate(px, HORIZON + (onPlatform ? 126 : ON_WATER.has(draw) && x < X.vines ? eye * 0.8 : eye) * k);
    c.scale(k, k);
    draw(c, paintFor(onPlatform ? 0.95 : k), turn, more ?? 0);
    c.restore();
  }
  if (!paved) platform(c, { at, lit, hour, edge });
  if (!still) wires(c, { at, S, color: lit(1)('#2a2422'), t });
  const fall = 1 - ease(2.2, 3.4, m);
  if (fall > 0) flakes(c, still ? 0 : t, fall, still);
}

function patch(c, color, x, y, w) {
  c.fillStyle = color;
  c.beginPath();
  c.ellipse(x, y, w, w * 0.13, 0, 0, 7);
  c.fill();
}

/** Rows of vines that run away from the line: as one passes, one looks down each of them for a moment. */
function vines(c, { at, near, eye, S }) {
  const side = near('#4f7f3a'), top = near('#86b14f'), earth = near('#b98d5c'), k0 = 0.4, k1 = 1.08, y = (k, up) => HORIZON + (eye - up) * k;
  const rows = Array.from({ length: Math.floor((X.sea - 700 - X.vines - 900) / 210) }, (_, i) => X.vines + 900 + i * 210).filter((x) => Math.abs(x - S) < 760 / k0);
  for (const x of rows.sort((a, b) => Math.abs(b - S) - Math.abs(a - S))) {
    const quad = (color, a, b, upA, upB) => { c.fillStyle = color; c.beginPath(); c.moveTo(at(a, k0), y(k0, upA)); c.lineTo(at(b, k0), y(k0, upB)); c.lineTo(at(b, k1), y(k1, upB)); c.lineTo(at(a, k1), y(k1, upA)); c.fill(); };
    quad(earth, x - 105, x + 105, 0, 0);
    const turned = x < S ? 42 : -42;
    c.beginPath();
    c.fillStyle = side;
    c.moveTo(at(x + turned, k0), y(k0, 0)); c.lineTo(at(x + turned, k0), y(k0, 115)); c.lineTo(at(x + turned, k1), y(k1, 115)); c.lineTo(at(x + turned, k1), y(k1, 0)); c.fill();
    quad(top, x - 42, x + 42, 115, 115);
  }
}

/** The wire beside the line goes up and down, up and down. */
function wires(c, { at, S, color }) {
  const last = X.platform - 1700, first = Math.floor((S - 1000) / POLES) * POLES;
  c.strokeStyle = color;
  c.lineWidth = 3;
  for (let x = first; x < S + 3 * POLES && x < last; x += POLES) {
    for (const [arm, y] of [[-100, 768], [100, 768], [-70, 698]]) {
      if (x + POLES > last) continue;
      c.beginPath();
      c.moveTo(at(x + arm, WIRE), HORIZON + (300 - y) * WIRE);
      c.quadraticCurveTo(at(x + arm + POLES / 2, WIRE), HORIZON + (300 - y + 330) * WIRE, at(x + arm + POLES, WIRE), HORIZON + (300 - y) * WIRE);
      c.stroke();
    }
    c.save();
    c.translate(at(x, WIRE), HORIZON + 300 * WIRE);
    c.scale(WIRE, WIRE);
    pole(c, () => color);
    c.restore();
  }
}

function flakes(c, t, alpha, still) {
  c.lineCap = 'round';
  for (const [x, y, near] of FLAKES) {
    const speed = 900 * near + 200, px = LEFT + ((((x * 1500 - speed * t) % 1500) + 1500) % 1500), py = 80 + ((y * 660 + 120 * near * t) % 660);
    c.strokeStyle = css([240, 246, 252], alpha * (0.45 + 0.4 * near));
    c.lineWidth = 2 + 2.6 * near;
    c.beginPath();
    c.moveTo(px, py);
    c.lineTo(px + (still ? 0.1 : 10 + 26 * near), py - (still ? 0 : 2 + 3 * near));
    c.stroke();
  }
}

/** The platform, its roof, and the sign, which is the only writing of the whole way. */
function platform(c, { at, lit, edge }) {
  const paint = lit(0.95), from = at(X.platform, 0.42);
  if (from > RIGHT + 40) return;
  const y = (k) => HORIZON + 126 * k, slab = (color, x, k0, k1) => { c.fillStyle = color; c.beginPath(); c.moveTo(at(x, k0), y(k0)); c.lineTo(2600, y(k0)); c.lineTo(2600, y(k1)); c.lineTo(at(x, k1), y(k1)); c.fill(); };
  c.fillStyle = paint('#5d4a50');
  c.fillRect(from, y(0.42) - 34, 3000, 40);                                                     // a low wall at the back
  slab(paint('#b59a86'), X.platform, 0.42, 2.3);
  slab(paint('#d9bfa2'), X.platform, 0.46, 0.9);
  slab(paint('#f0c25a'), X.platform, 1.34, 1.46);
  const roof = X.platform + 260;
  c.fillStyle = paint('#33414d');
  c.beginPath(); c.moveTo(at(roof, 0.62), HORIZON - 440 * 0.62); c.lineTo(2600, HORIZON - 440 * 0.62); c.lineTo(2600, 0); c.lineTo(at(roof, 1.1), 0); c.fill();
  c.fillStyle = paint('#6b7f8c');
  c.fillRect(at(roof, 0.62), HORIZON - 440 * 0.62, 2600, 9);
  for (let x = roof + 300; x < X.end + 3000; x += 575) { const px = at(x, 0.62); if (px > 0 && px < 1600) { c.fillStyle = css(edge, 0.95); c.fillRect(px - 46, HORIZON - 440 * 0.62 - 12, 92, 7); } }
}
export function drawSign(c, t) {
  const k = 0.72, x = MIDDLE + (X.end - way(t)) * k;
  if (x > 2100) return;
  const paint = (hex) => { const { on } = light(mile(t)); return css(rgb(hex).map((v, i) => Math.min(255, v * on[i] ** 0.2))); };
  c.save();
  c.translate(x, 214);
  fill(c, paint('#2b333b'), 'M-232-150h8v110h-8zM224-150h8v110h-8z');
  fill(c, paint('#1a2f63'), 'M-330-52H330Q340-52 340-42V42Q340 52 330 52H-330Q-340 52-340 42V-42Q-340-52-330-52z');
  c.strokeStyle = paint('#f4efe2');
  c.lineWidth = 3.5;
  c.strokeRect(-328, -41, 656, 82);
  c.fillStyle = paint('#fffaf0');
  c.font = '600 62px "DIN Alternate", "Nebelquell Sign", Bahnschrift, "Roboto Condensed", "Arial Narrow", sans-serif';
  c.textAlign = 'center';
  c.textBaseline = 'alphabetic';
  c.fillText('Barcelona Sants', 0, 21);
  c.restore();
}
