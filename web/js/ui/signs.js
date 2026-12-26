/** The doors as they look in the pictures, for the help: their German signs, which src/props_doors.py writes and src/sets.py hangs up. */
export const SIGNS = { lobby: 'EMPFANGSHALLE', office: 'PORTIER', dining: 'SPEISESAAL', kitchen: 'KÜCHE', gallery: 'WINTERGALERIE',
  library: 'LESESAAL', treatment: 'HYDROTHERAPIE', boiler: 'KESSELRAUM', baths: 'BADEHAUS', spring: 'QUELLKAMMER', station: 'SEILBAHN',
  corridor: 'OBERGESCHOSS', room22: 'ZIMMER 22', room14: 'ZIMMER 14', cardroom: 'SPIELZIMMER', ballroom: 'BALLSAAL', direction: 'DIREKTION', surgery: 'ORDINATION',
  chapel: 'KAPELLE', tower: 'GLOCKENTURM', laundry: 'WÄSCHEREI', winecellar: 'WEINKELLER' };
export const EXIT = 'AUSGANG', LIFT = 'AUFZUG';

/** Doors with a sign that no camera shows: the picture ends below it, pipes cover it, or it is only seen from the side. By what one
 *  finds them instead. */
export const PLACES = {
  lobby_gallery: 'the double door between the clock and the stairs',
  kitchen_dining: 'the wooden door next to the shelf with the pots',
  gallery_library: 'the door at the end, past the snow',
  treatment_boiler: 'the iron door between the needle shower and the valves',
  treatment_baths: 'the double door next to the pump panel',
  boiler_treatment: 'the iron door without the green light',
  baths_spring: 'the bronze door next to the wall lamp',
  corridor_room22: 'the door across from the lift',
  corridor_surgery: 'the last door before the iron door at the end',
  cardroom_corridor: 'the door across from the drinks cabinet',
  cardroom_ballroom: 'the door next to the masks',
  chapel_tower: 'the oak door near the altar',
  laundry_corridor: 'the iron door',
};

/** What can be read over a door of this room: the room behind it, or the lit exit sign instead, or that it is the lift. Null if nothing can. */
export function signOver(room, { id, to, pos, style }) {
  if (style === 'lift') return LIFT;
  const lit = room.decor.some(({ prop, pos: [x, y] }) => prop === 'exit_sign' && Math.hypot(x - pos[0], y - pos[1]) < 1);
  if (lit) return EXIT;
  return room.size[2] > 3.1 && !(id in PLACES) ? SIGNS[to] : null;            // no signs under a low ceiling
}
