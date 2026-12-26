/**
 * The way home, inside: the window of the compartment with its sill, two cups and the curtains, what the pane shows of the two men, and Olivia.
 * Drawn once for every light of the day (createRoom) and then only laid one over the other: room.draw(c, t, still) paints over drawLand().
 */
import { box, disc, line, shape } from './introkit.js';
import { clamp, css, ease, light, mile, pace, STOP, sun } from './journey.js';
import { bodies, christoph, jhon, olivia } from './trainfolk.js';

const LIGHTS = [0.6, 3.8, 7, 10.6, 13.5];          // the miles for whose light the compartment is drawn
const SILL = 704;
const OLIVIA = { x: 412, size: 0.66 }, MEN = { x: 1096, size: 0.98 };
const BLINKS = [2.9, 7, 7.34, 11.4, 15.9];      // seconds

const frame = (grow, r) => { const x = 96 - grow, y = 86 - grow, w = 1408 + 2 * grow, h = 618 + 2 * grow, q = r + grow; return `M${x + q} ${y}h${w - 2 * q}a${q} ${q} 0 0 1 ${q} ${q}v${h - 2 * q}a${q} ${q} 0 0 1 ${-q} ${q}h${2 * q - w}a${q} ${q} 0 0 1 ${-q} ${-q}v${2 * q - h}a${q} ${q} 0 0 1 ${q} ${-q}z`; };
const ring = (color, out, within) => shape(color, frame(out, 40) + frame(within, 40), 'fill-rule="evenodd"');

const curtain = () => `${shape('#8f322c', 'M-20-20H176C182 150 160 330 104 470C92 500 86 520 88 552C98 640 124 700 140 776H-20z')}
  ${shape('#742520', 'M-20-20H30C52 180 44 360 20 540C22 630 30 710 26 776H-20zM82-20H112C116 170 96 340 56 520L48 552C54 640 66 710 70 776H50C44 690 34 620 34 552C70 380 92 200 82-20z')}
  ${shape('#ab473c', 'M140-20H160C164 160 142 330 92 474L78 540C100 350 146 180 140-20zM92 610C104 680 116 730 122 776H110C102 730 94 680 88 626z')}
  ${shape('#d6ae62', 'M-20 536Q40 566 94 540L92 566Q40 592-20 562z')}${line('M-20 549Q40 578 92 553', '#9a7838', 3)}`;
const cup = (x, turn) => `<g transform="translate(${x} 744) scale(${turn} 1)">${shape('#000', 'M-58 8Q0 22 66 10Q40-4-40-4z', 'opacity=".25"')}${shape('#d9d2c0', 'M-52 2Q0 18 52 2Q30-8 0-8T-52 2z')}
  ${line('M30-50q30-2 26 18q-4 18-34 18', '#d9d2c0', 9)}${shape('#f1ecdf', 'M-34-62H34C34-30 26-6 14 0H-14C-26-6-34-30-34-62z')}${shape('#d9d2c0', 'M12-62H34C34-30 26-6 14 0H4C12-14 14-40 12-62z')}
  ${shape('#2f7a70', 'M-33-46Q0-40 33-46L32-36Q0-30-32-36z')}<ellipse cx="0" cy="-62" rx="34" ry="8" fill="#f8f4ea"/><ellipse cx="0" cy="-61" rx="28" ry="5.6" fill="#4a2a18"/></g>`;
/** The iced heart from the hotel, with the bite that was missing. */
const heart = () => `<g transform="translate(800 748) rotate(-8) scale(.62)">${shape('#8a4b26', 'M0 26C-44 4-50-30-26-36C-12-40-2-30 0-22C2-30 14-40 28-34C30-24 38-22 36-12C44-10 42 0 32 4C24 14 12 22 0 26z')}${line('M-4 16C-34 0-38-24-24-28C-12-31-4-20 0-12', '#fff6e4', 4)}</g>`;

/** The end of a bench, on which Olivia stands. */
const seat = () => `${shape('#1d4f49', 'M-20 1020V926H440Q474 928 478 962V1020z')}${shape('#2f766c', 'M-20 914Q-20 900 0 900H424Q462 902 466 930Q466 946 440 948H-20z')}
  ${line('M-20 948H440Q466 946 466 928', '#d6ae62', 4)}${line('M70 956V1020M190 956V1020M310 956V1020M420 956V1020', '#174039', 4)}`;

const compartment = () => `
  ${shape('#2f5f57', `M-20-20H1620V1020H-20z${frame(30, 40)}`, 'fill-rule="evenodd"')}
  ${line(Array.from({ length: 21 }, (_, i) => `M${i * 80} -20V40`).join(''), '#274f49', 3)}
  ${box(-20, 772, 1640, 250, '#7c4d2f')}${line(Array.from({ length: 11 }, (_, i) => `M${40 + i * 152} 800V1020`).join(''), '#633b23', 5)}${box(-20, 748, 1640, 38, '#5f3921')}${box(-20, 770, 1640, 4, '#d6ae62')}
  ${ring('#8f5d38', 44, 0)}${ring('#a8714a', 44, 34)}${ring('#5a3821', 14, 0)}${ring('#d6ae62', 6, 0)}
  ${[[74, 64], [1526, 64]].map(([x, y]) => disc(x, y, 6, '#d6ae62')).join('')}
  ${curtain()}<g transform="translate(1600 0) scale(-1 1)">${curtain()}</g>
  ${box(20, SILL - 2, 1560, 22, '#b98154')}${box(20, SILL + 20, 1560, 30, '#80502f')}${box(20, SILL + 48, 1560, 6, '#5a3821')}${line(`M20 ${SILL}H1580`, '#d9a374', 3)}
  ${shape('#c08a5b', `M640 ${SILL + 22}H960L1010 800H590z`)}${line(`M640 ${SILL + 22}H960`, '#8a5936', 3)}${box(586, 798, 428, 13, '#d6ae62')}${box(586, 809, 428, 5, '#8c6a30')}${shape('#5a3821', 'M690 814H910L860 1020H740z')}
  ${heart()}${cup(712, -1)}${cup(884, 1)}
  ${seat()}<g transform="translate(1600 0) scale(-1 1)">${seat()}</g>`;

/** Every colour of a drawing in another light. */
const inLight = (markup, on) => markup.replace(/#([0-9a-f]{3}|[0-9a-f]{6})\b/g, (hex) => {
  const long = hex.length === 4 ? hex.replace(/[0-9a-f]/g, '$&$&') : hex;
  return `#${[1, 3, 5].map((i, k) => Math.round(clamp(parseInt(long.slice(i, i + 2), 16) * on[k], 0, 255)).toString(16).padStart(2, '0')).join('')}`;
});
async function sprite(markup, [x, y, w, h], scale) {
  const image = new Image(), canvas = Object.assign(document.createElement('canvas'), { width: Math.ceil(w * scale), height: Math.ceil(h * scale) });
  image.src = `data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="${canvas.width}" height="${canvas.height}" viewBox="${x} ${y} ${w} ${h}">${markup}</svg>`)}`;
  await image.decode();
  canvas.getContext('2d').drawImage(image, 0, 0, canvas.width, canvas.height);
  return (c) => c.drawImage(canvas, x, y, w, h);
}

/** scale: pixels of the screen for one unit of the picture. */
export async function createRoom(scale) {
  const HEAD = [-100, -250, 200, 300], DOG = scale * OLIVIA.size;
  const [walls, people, [chest, awake, blink, asleep]] = await Promise.all([
    Promise.all(LIGHTS.map((m) => sprite(inLight(compartment(), light(m).room), [0, 0, 1600, 1000], scale))),
    Promise.all(LIGHTS.map((m) => { const { room } = light(m), on = room.map((v) => Math.min(1, v * 1.18 + 0.04));
      return Promise.all([[olivia.body, [-290, -110, 370, 470]], [olivia.head, [-60, -80, 210, 160]], [olivia.tail, [-80, -120, 110, 150]]].map(([part, frame]) => sprite(inLight(part(), on), frame, DOG))); })),
    Promise.all([sprite(bodies(), [-250, -190, 520, 220], scale), sprite(christoph(), HEAD, scale), sprite(christoph(true), HEAD, scale), sprite(jhon(), HEAD, scale)]),
  ]);
  const pane = Object.assign(document.createElement('canvas'), { width: Math.ceil(620 * scale), height: Math.ceil(480 * scale) }), p = pane.getContext('2d');

  /** Which two lights the hour lies between: calls paint(i, alpha) for one or two of them. */
  function hours(t, paint) {
    const m = mile(t), i = clamp(LIGHTS.findLastIndex((at) => at <= m), 0, LIGHTS.length - 2), u = ease(LIGHTS[i], LIGHTS[i + 1], m);
    if (u < 1) paint(i, 1);
    if (u > 0) paint(i + 1, u);
  }
  function placed(c, x, y, turn, size, paint) {
    c.save();
    c.translate(x, y);
    c.rotate(turn * Math.PI / 180);
    c.scale(size, size);
    paint(c);
    c.restore();
  }

  /** What the pane shows: the lamp behind them at night, and the evening sun on their faces. */
  function reflection(c, t, still, { glass, room }) {
    const sway = still ? 0 : Math.sin(t * 1.9) * 0.7 * pace(t), breath = still ? 0 : Math.sin(t * 1.25), closer = ease(9.6, 11.6, mile(t));
    p.setTransform(scale, 0, 0, scale, 300 * scale, 450 * scale);
    p.clearRect(-300, -450, 620, 480);
    p.save();
    p.scale(1, 1 + breath * 0.006);
    chest(p);
    const shut = !still && BLINKS.some((at) => t > at && t < at + 0.15);
    placed(p, -72, -150 - breath * 0.8, 3 + 5.5 * closer + sway, 1, shut ? blink : awake);
    placed(p, 128 - 3 * closer, -122 - breath * 1.6, -25 - 1.5 * closer + sway * 1.3, 1, asleep);
    p.restore();
    p.globalCompositeOperation = 'source-atop';
    p.fillStyle = css(room.map((v, i) => 255 * Math.min(1, v * [1.1, 1, 0.94][i] + [0.34, 0.2, 0.06][i])), 0.34);
    p.fillRect(-300, -450, 620, 480);
    p.globalCompositeOperation = 'source-over';
    for (const [dx, dy, alpha] of [[9, -5, 0.24], [0, 0, 0.8]]) {
      c.globalAlpha = glass * alpha;
      c.drawImage(pane, MEN.x - 300 * MEN.size + dx, SILL - 450 * MEN.size + dy, 620 * MEN.size, 480 * MEN.size);
    }
    c.globalAlpha = 1;
  }

  /** She looks where the train is going, and is glad when it arrives, in her own way. */
  function dog(c, t, still, faint = 1) {
    const look = still ? -4 : -5 + 4 * Math.sin(t * 0.7) - 9 * ease(4.5, 5.4, t) * (1 - ease(6.7, 7.8, t)) + 5 * ease(STOP - 2.6, STOP - 1.4, t);
    const glad = ease(STOP - 1.8, STOP - 0.6, t), wag = still ? 0 : 6 * (1 - glad) * Math.sin(t * 3.4) + 20 * glad * Math.sin(t * 14);
    hours(t, (i, alpha) => {
      c.globalAlpha = alpha * faint;
      const [body, head, tail] = people[i];
      placed(c, -258, 192, wag - 6, 1, tail);
      body(c);
      placed(c, -30, -116, look, 1.08, head);
    });
    c.globalAlpha = 1;
  }

  return {
    draw(c, t, still = false) {
      const m = mile(t), hour = light(m), disc = sun(m), evening = ease(8.4, 11, m) * (1 - 0.45 * ease(12, 13.4, m));
      reflection(c, t, still, hour);
      placed(c, OLIVIA.x + 30, SILL - 12, 0, OLIVIA.size * 0.94, () => dog(c, t, still, hour.glass * 0.34));
      const shine = c.createLinearGradient(300, 86, 900, 704);                                   // the pane itself
      [[0, 0], [0.3, 0.07], [0.42, 0.02], [0.5, 0.06], [0.62, 0]].forEach(([u, alpha]) => shine.addColorStop(u, `rgb(255 255 255 / ${alpha})`));
      c.fillStyle = shine;
      c.fillRect(96, 86, 1408, 618);
      frost(c, 1 - ease(1.6, 3.6, m));
      hours(t, (i, alpha) => { c.globalAlpha = alpha; walls[i](c); });
      c.globalAlpha = 1;
      steam(c, still ? 1 : t);
      placed(c, OLIVIA.x, SILL, 0, OLIVIA.size, () => dog(c, t, still));
      if (evening > 0) {                                                                           // the low sun comes in
        const beam = c.createRadialGradient(disc.x, disc.y, 30, disc.x, disc.y, 860);
        [[0, 0.3], [0.25, 0.17], [1, 0]].forEach(([u, alpha]) => beam.addColorStop(u, css([255, 190, 104], alpha * evening)));
        c.globalCompositeOperation = 'screen';
        c.fillStyle = beam;
        c.fillRect(0, 0, 1600, 1000);
        c.globalCompositeOperation = 'source-over';
      }
    },
  };
}

/** Ice in the corners of the pane, until the sun is up. */
function frost(c, left) {
  if (left <= 0) return;
  for (const [x, y, turn] of [[96, 704, -0.25], [1504, 704, 0.25], [96, 86, 0], [1504, 86, 0]]) {
    const ice = c.createRadialGradient(x, y, 20, x, y, 330);
    [[0, 0.75], [0.5, 0.34], [1, 0]].forEach(([u, alpha]) => ice.addColorStop(u, `rgb(226 238 248 / ${alpha * left * (y > 400 ? 1 : 0.55)})`));
    c.fillStyle = ice;
    c.fillRect(96, 86, 1408, 618);
    if (!turn) continue;
    c.strokeStyle = `rgb(240 248 255 / ${0.6 * left})`;
    c.lineWidth = 2.4;
    const flip = x < 800 ? 1 : -1;
    for (let i = 0; i < 7; i++) {                                                                  // ferns
      const a = -0.14 - i * 0.2, long = (230 - i * 14) * (0.8 + 0.3 * Math.sin(i * 5));
      c.beginPath();
      c.moveTo(x, y);
      for (let u = 0.1; u <= 1; u += 0.1) {
        const px = x + flip * Math.cos(a - u * 0.25) * long * u, py = y + Math.sin(a - u * 0.25) * long * u, twig = 26 * (1 - u) + 5;
        c.lineTo(px, py);
        c.moveTo(px + flip * Math.cos(a + 0.8) * twig, py + Math.sin(a + 0.8) * twig);
        c.lineTo(px, py);
        c.lineTo(px + flip * Math.cos(a - 1) * twig, py + Math.sin(a - 1) * twig);
        c.moveTo(px, py);
      }
      c.stroke();
    }
  }
}

function steam(c, t) {
  c.lineCap = 'round';
  c.lineWidth = 5;
  for (const [x, late] of [[712, 0], [884, 1.7]]) for (const side of [-9, 9]) {
    const rise = (t * 0.32 + late + side * 0.03) % 1;
    c.strokeStyle = `rgb(255 250 240 / ${0.34 * Math.sin(rise * Math.PI)})`;
    c.beginPath();
    for (let i = 0; i <= 10; i++) { const u = i / 10; c.lineTo(x + side + Math.sin(u * 5 + t * 1.3 + late) * (3 + 9 * u), 668 - rise * 50 - u * 62); }
    c.stroke();
  }
}
