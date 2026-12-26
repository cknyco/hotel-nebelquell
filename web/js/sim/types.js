/**
 * Shared vocabulary of NEBELQUELL: typedefs and constants only, no logic.
 * Rules (sim/), renderer (view/), interface (ui/) and audio are all written against this file.
 *
 * Part two, "The Night of the Masks", is marked "act2". What is new belongs to whoever owns its folder:
 *   rooms      src/props*, sets*, mats*, render.py -> assets/bg, depth     the pictures; props are described in world_act2_*.py
 *   figures    src/steeped*, foes.py, items3d.py -> assets/chars, items, case     ANIMS, THINGS, CASE_PICTURES
 *   sound      src/audio.py and what it calls -> assets/audio                     MUSIC, AMBIENCE, SOUNDS
 *   rules      web/js/sim, main.js                                                state, commands, events
 *   interface  web/js/ui, input.js, save.js, view/, web/data/*.es.json            the notebook, the rings, the guest book
 *   olivia     src/olivia*, assets/chars/olivia.*, assets/audio/olivia            the dachshund in room 22
 *
 * Units: metres, seconds, radians. z is up, floors are z = 0, every room has its own origin at its south-west corner.
 * Yaw 0 faces +x and grows counter-clockwise, so forward is [cos(yaw), sin(yaw)].
 */

export const STEP = 1 / 60;            // fixed simulation step
export const STATE_VERSION = 2;        // saved states with another version are not loaded
export const INVENTORY_SLOTS = 8;
export const ITEM_REACH = 1.1;         // player.pos to item.pos, in plan view
export const DOOR_REACH = 1.1;         // player.pos to door.pos
export const DOOR_ARRIVE = 0.9;        // arriving actors stand this far from the door, along the door's yaw
export const DOOR_SECONDS = 1.6;       // length of mode 'door'; the room changes at half time
export const WAKE_DISTANCE = 2.2;      // a dormant Steeped with an empty `wake` list rises when the player is this near
export const PHONE_RING_SECONDS = 4;   // a waiting telephone rings this often while the player is in its room
export const SUBTITLE_SECONDS = 3.5;   // time each line of a non-pausing dialogue stays up

/** The way of 24 December. ROOMS, ENDINGS and ITEMS stay as they were: whoever plays only these never needs act2. */
export const ROOMS = ['lobby', 'office', 'dining', 'kitchen', 'gallery', 'library', 'treatment', 'boiler', 'baths',
  'spring', 'station'];

export const ACT2_ROOMS = ['corridor', 'room22', 'room14', 'cardroom', 'ballroom', 'direction', 'surgery', 'chapel', 'tower',
  'laundry', 'winecellar'];

/** play: the world runs. door: a door transition runs. In every other mode the world stands still.
 *  act2: notebook: Jhon's sketchbook with the case is open. accuse: Jhon is at the Midnight Clock. sign: the guest book asks. */
export const MODES = ['play', 'door', 'dialogue', 'note', 'puzzle', 'inventory', 'storage', 'stove', 'ending', 'dead',
  'notebook', 'accuse', 'sign'];
/** Menus and papers: nothing moves at all, not even a clip. */
export const STILL_MODES = ['note', 'puzzle', 'inventory', 'storage', 'stove', 'notebook', 'accuse', 'sign'];

export const ENDINGS = ['ring', 'rescued', 'late'];
/** Boarding with flag case_solved: midnight with the ring, peace without. guests: both questions of the guest book got a yes. */
export const ACT2_ENDINGS = ['peace', 'midnight', 'guests'];

export const WEAPONS = ['knife', 'pistol', 'shotgun', 'flare_gun'];
export const AMMO = ['pistol_ammo', 'shells', 'flares'];
export const HEALING = ['bandage', 'tonic'];
export const FOOD = ['gingerbread', 'stollen', 'gingerbread_heart'];
export const HERBS = ['arnica', 'sage', 'pine_honey'];
export const TEAS = ['mender_tea', 'steady_tea', 'breath_tea', 'holy_tea'];   // recipes and effects: brewing.js
export const KEY_ITEMS = ['freezer_key', 'gallery_key', 'treatment_key', 'fuse', 'flask', 'station_key', 'ring'];
export const ITEMS = [...WEAPONS, ...AMMO, ...HEALING, ...FOOD, ...HERBS, ...TEAS, ...KEY_ITEMS];
export const ACT2_ITEMS = ['hare_mask', 'tower_key'];           // key items; models and pictures like those of ITEMS

/** act2: models in chars/items.json that are no items: they have no picture and no name. */
export const THINGS = {
  slip: 'a black envelope with a silver edge, 16 x 11 cm, lying flat; the same one for all nine, whatever is in it',
  guest_book: 'the open guest book of the lobby, a pen across it, 45 x 32 cm; lies on the counter from the rescue on',
  glocke_bell: 'Herr Glocke\'s bell from his figure, standing on its rim, cracked side to the front; for the ending "midnight"',
};

/** act2: pictures of the notebook, assets/case/<id>.webp, square: a person is a mask in that person's colour. The ids are
 *  those of the options in world.case; a Line whose portrait is one of them is spoken by the guilty one behind that mask. */
export const CASE_PICTURES = ['tobler', 'wimmer', 'kern', 'moser', 'quell', 'lenz',
  'ice_axe', 'brine_cask', 'poker', 'coal_shovel', 'sluice_wheel', 'blasting_charge',
  'winecellar', 'surgery', 'boiler', 'baths', 'laundry', 'chapel'];
/** act2: the nine places for the evidence, in the same folder, by the ids of world.case.facts. One picture for yes and no, so that
 *  it tells nothing: a glove, a menu with names, two shoes on a stair, a spoon and a glass, a scale, a tablecloth, a lamp, a tile, a door. */
export const FACT_PICTURES = ['smokes', 'left', 'limps', 'rings', 'heavy', 'soot', 'below', 'tiled', 'warm'];

/** Clip names per character model. `anim` in the state is always one of these. */
export const ANIMS = {
  jhon: ['idle', 'walk', 'run', 'back', 'aim', 'aim_up', 'aim_down', 'shoot', 'reload', 'knife', 'hurt', 'grabbed',
    'limp', 'take', 'pickup', 'die', 'hug'],
  christoph: ['wait', 'idle', 'walk', 'run', 'hug'],
  steeped_a: ['idle', 'shamble', 'lunge', 'bite', 'hit', 'fall', 'down', 'rise', 'dance'],
  steeped_b: ['idle', 'shamble', 'lunge', 'bite', 'hit', 'fall', 'down', 'rise', 'dance'],
  steeped_c: ['idle', 'shamble', 'lunge', 'bite', 'hit', 'fall', 'down', 'rise', 'dance'],
  /** act2: a Steeped in evening dress and a half mask, stiff with crust. */
  steeped_d: ['idle', 'shamble', 'lunge', 'bite', 'hit', 'fall', 'down', 'rise', 'dance'],
  /** act2: the guilty one, the same figure for all six: a black hooded cloak to the floor, white gloves, and the mask of
   *  world.case for the person who did it (six ranges in the file, named like the masks: raven, swan, owl, cat, peacock, fox).
   *  shamble: a quick, silent glide. carried: limp over Herr Glocke's left shoulder, origin at Glocke's feet. */
  guilty: ['idle', 'shamble', 'lunge', 'bite', 'hit', 'fall', 'down', 'rise', 'carried'],
  glocke: ['idle', 'walk', 'swing', 'stunned', 'recover'],
  /** act2, see olivia.js. While she lies, her pos is the spot under her head. */
  olivia: ['idle', 'stroll', 'trot', 'sit', 'wag', 'scratch', 'stroke', 'lie_down', 'sleep', 'lie', 'lie_wag', 'lie_stroke', 'get_up', 'hop_up', 'hop_down', 'dance'],
};

/** Clips that a character file from before they were made lacks, and what is shown until it has been exported again. */
export const STAND_INS = { take: 'pickup' };

/** act2: until their files are there. dance: salsa, the basic step on the spot and a turn, stiff and with great joy, loops; Jhon and
 *  Christoph hug instead, because their files and Herr Glocke's are frozen and get no new clips. The renderer falls back to these
 *  without a word. */
export const ACT2_STAND_INS = { clips: { dance: 'idle', carried: 'down' }, models: { steeped_d: 'steeped_a', guilty: 'steeped_a' } };

/** Speaker portraits: web/assets/portraits/<name>.webp, cropped from anchors/<name>.png. */
export const PORTRAITS = ['jhon_front', 'jhon_side', 'jhon_three_quarter', 'christoph_front', 'christoph_side',
  'christoph_three_quarter'];
/** The same pictures cut closer by ui/portrait.js: his brows and eyes without the smile, for lines that are no fun. */
export const CLOSE_UPS = { jhon_grave: 'jhon_front' };

/** Looping music. Room tracks come from room.music; the rest are chosen by the rules (see state.music). */
export const MUSIC = {
  mus_title: 'title screen; the interface starts it, the rules never do',
  mus_hall: 'lobby, gallery, library',
  mus_safe: 'office; calm and warm; act2: room22, too',
  mus_dread: 'dining, kitchen',
  mus_depths: 'treatment, boiler, baths',
  mus_spring: 'spring',
  mus_station: 'station before the car is started',
  mus_chase: 'any room while Herr Glocke is in it and not stunned',
  mus_finale: 'station from flag car_started until boarding',
  mus_ring: 'ending "ring"',
  mus_rescued: 'ending "rescued"',
  mus_late: 'ending "late"',
  mus_dead: 'mode "dead"',
  // act2
  mus_upstairs: 'corridor, room14, cardroom, direction, surgery: the hall music gone quiet, a clock, now and then two notes of a waltz',
  mus_ours: 'the tender version of their own melody: the interface plays it from the radio in room 22 when their song cannot be heard or '
    + 'the setting "Live stream" is on; the rules never do',
  mus_ball: 'ballroom: a gramophone waltz at half speed, out of tune, very beautiful',
  mus_chapel: 'chapel, tower: organ and wind, almost nothing, kind',
  mus_guilty: 'any room while the guilty one is in it and up: the waltz of the ballroom, too fast',
  mus_peace: 'ending "peace"',
  mus_midnight: 'ending "midnight": the waltz in tune at last',
  mus_guests: 'ending "guests", from its first line on: salsa of our own, a whole band, one two three, five six seven',
  mus_terrace: 'after the way home: their melody once, on a guitar in the evening; it ends, 34.5 s, no loop; the interface plays it',
};

/** Looping room beds, from room.ambience. They play under the music. */
export const AMBIENCE = {
  amb_hall: 'large cold hall, distant wind, timber ticking',
  amb_small: 'small warm room, stove, faint radio hiss',
  amb_kitchen: 'dripping tap, cold-store hum',
  amb_wind: 'wind and snow against glass',
  amb_fire: 'low fire, clock',
  amb_water: 'water in pipes and basins, long tiled echo',
  amb_boiler: 'burner rumble, knocking pipes',
  amb_cave: 'deep slow bubbling, stone echo',
  amb_station: 'open mountain wind, cable creak',
  // act2
  amb_corridor: 'a lamp swinging on its chain, old boards, far doors',
  amb_ballroom: 'large hall, crystal touching crystal, needle crackle of the gramophone',
  amb_chapel: 'small stone room, candles, a slow breath from the crack in the floor',
  amb_tower: 'storm through open arches, a rope against wood',
  amb_laundry: 'simmering coppers, drops from wet sheets, steam',
  amb_cellar: 'drops into deep water, casks settling',
  amb_train: 'the way home: from inside a night train, 18 s, no loop; it slows down from 12.9 s on and stands at 17.3 s; the interface plays it',
};

/**
 * One-shot sounds. The audio module plays them only on `sound` events, or on direct interface use for ui_*.
 * Named in world.json: Effect.sound, Lock.sound, WeaponDef.sound and reloadSound, Puzzle.sounds. The rules send all
 * others by name when the described thing happens.
 */
export const SOUNDS = {
  ui_move: 'interface: selection moved', ui_select: 'interface: confirmed', ui_back: 'interface: closed',
  ui_error: 'interface or rules: not possible, inventory full',
  note_open: 'a note is opened', item_pickup: 'ammo, healing or weapon taken', key_pickup: 'key item taken',
  door_wood: 'door of style wood or double opens', door_metal: 'door of style metal or sluice opens',
  door_locked: 'locked door tried', door_unlock: 'key turned', door_bolt: 'bolt drawn',
  door_crust: 'mineral crust dissolves from the bathhouse door',
  step_stone: 'footstep', step_wood: 'footstep', step_carpet: 'footstep', step_tile: 'footstep', step_metal: 'footstep',
  step_steeped: 'wet dragging footstep of a Steeped',
  pistol_shot: '', shotgun_shot: '', flare_shot: '', knife_swing: '', dry_fire: 'trigger pulled on an empty weapon',
  pistol_reload: '', shotgun_reload: '', flare_reload: '',
  hit_crust: 'a shot lands on a Steeped', hit_knife: 'the knife lands on a Steeped',
  jhon_hurt: '', jhon_grabbed: 'effort while held', jhon_die: '', heal_bandage: '', heal_tonic: '',
  herb_pickup: 'dry leaves into the herb tin', stove_door: 'iron door of the tiled stove', tea_pour: 'water into a cup',
  tea_drink: '', food_eat: 'gingerbread or stollen',
  steeped_moan: 'idle call, now and then', steeped_alert: 'notices the player', steeped_lunge: '', steeped_bite: '',
  steeped_hurt: '', steeped_fall: '', steeped_rise: 'crust cracking as one gets up',
  glocke_toll: 'his bell; gain rises as he gets nearer, also from other rooms', glocke_step: 'heavy step',
  glocke_swing: 'chain through the air', glocke_hit: 'bullet or chain on bronze', glocke_stunned: 'long falling toll',
  glocke_recover: 'he starts again', glocke_door: 'he forces a door',
  phone_ring: 'house telephone rings', phone_pickup: 'receiver lifted', radio_save: 'radio transmission, game saved',
  trunk_open: 'storage trunk', freezer_open: 'cold locker opens',
  pump_start: 'fuse goes in, the pump starts up and settles',
  barometer_turn: 'one mark on a barometer', valve_turn: 'one turn of a valve',
  bell_lark: 'smallest bell, C6', bell_blackbird: 'A5', bell_stag: 'E5', bell_ox: 'largest bell, A4',
  puzzle_wrong: '', puzzle_solved: '', pool_drain: 'the great pool empties, about 6 s',
  crust_break: 'crust falls off Christoph\'s boots',
  car_power: 'car motor winds up, long', car_ready: 'departure bell, two strokes', car_depart: 'cable car leaves',
  // act2
  lift_ride: 'water rushes in the wall, the lift comes down and stops; also instead of the door sound of style lift',
  doorman_bow: 'clockwork: two ratchets, a bow, the door gives way',
  safe_dial: 'one number on a safe dial, a dry click', safe_open: 'bolts draw back, a heavy iron door',
  pipes_who: 'far away in the pipes one breathed word, "who"; now and then in the new rooms until the case is solved',
  slip_open: 'a stiff envelope is opened', notebook_open: 'the notebook is opened or closed',
  notebook_write: 'a pencil writes one short line', notebook_strike: 'a pencil strikes out one name',
  notebook_glow: 'one name is left in a column: a warm small chime',
  ring_turn: 'a brass ring of the Midnight Clock turns by one name', ring_lock: 'a ring was right: it clicks into place and hums',
  clock_wrong: 'one deep stroke of the Midnight Clock, lamps fail, crystal rattles',
  clock_right: 'twelve strokes, each softer than the one before, about 14 s',
  all_rest: 'far and near, bodies lie down one after the other, then a long quiet breath of the whole house',
  mask_alert: 'the guilty one notices Jhon: a gasp behind papier-mâché', mask_lunge: '', mask_hurt: '', mask_fall: '',
  step_mask: 'a dancing shoe on the floor, quick and light',
  glocke_takes: 'the chain once round the mask, a lift, cloth over leather', glocke_hum: 'he hums a few notes of the waltz, in tune, kind',
  bell_down: 'a bronze bell is set down on iron, carefully', pen_write: 'two names with a steel pen',
  lights_on: 'every lamp of the house at once, and the needle of the gramophone jumps',
  olivia_tag: 'the tag on her collar', olivia_sigh: 'she lies down',
  step_olivia_stone: 'four small paws', step_olivia_wood: '', step_olivia_carpet: '', step_olivia_tile: '',
};
/** act2: the names above that are new, for tests that must know what need not be there yet. */
export const ACT2_SOUNDS = ['mus_upstairs', 'mus_ours', 'mus_ball', 'mus_chapel', 'mus_guilty', 'mus_peace', 'mus_midnight', 'mus_guests', 'mus_terrace',
  'amb_corridor', 'amb_ballroom', 'amb_chapel', 'amb_tower', 'amb_laundry', 'amb_cellar', 'amb_train',
  'lift_ride', 'doorman_bow', 'safe_dial', 'safe_open', 'pipes_who', 'slip_open', 'notebook_open', 'notebook_write', 'notebook_strike',
  'notebook_glow', 'ring_turn', 'ring_lock', 'clock_wrong', 'clock_right', 'all_rest', 'mask_alert', 'mask_lunge', 'mask_hurt',
  'mask_fall', 'step_mask', 'glocke_takes', 'glocke_hum', 'bell_down', 'pen_write', 'lights_on',
  'olivia_tag', 'olivia_sigh', 'step_olivia_stone', 'step_olivia_wood', 'step_olivia_carpet', 'step_olivia_tile'];    // hers have an index.json of their own, olivia/

/** Flags that the rules set themselves. All other flags come from Effect.sets in world.json. */
export const SIM_FLAGS = {
  escaped: 'first time the player leaves the boiler room after flag fuse_taken',
  car_ready: 'finale.powerSeconds after flag car_started',
  boarded: 'the player used the board interaction',
  // act2; the flags of world.case.clock (wrong_1 to wrong_3, case_solved) are applied by the rules at the Midnight Clock
  bell_down: 'ending "midnight" begins: he has set his bell down beside the car',
};

/**
 * @typedef {[number, number]} Vec2
 * @typedef {[number, number, number]} Vec3
 * @typedef {string[]} Condition  flag names; all must hold. "!name" means the flag is not set. [] is always true.
 *
 * @typedef {Object} Effect  applied once, in this order: takes, gives, sets, sound, dialogue
 * @property {string[]} [takes]                          key items removed from state.keyItems
 * @property {{type:string, count:number}[]} [gives]     put into inventory or keyItems; overflow goes to storage
 * @property {string[]} [sets]                           flags to set
 * @property {string} [sound]
 * @property {string} [dialogue]                         dialogue id to start
 */

/**
 * web/data/world.json
 * @typedef {Object} World
 * @property {{room:string, pos:Vec2, yaw:number, inventory:Slot[]}} start
 * @property {Object<string, Room>} rooms
 * @property {Object<string, ItemDef>} items
 * @property {Object<string, {title:string, pages:string[]}>} notes      pages may contain "\n"
 * @property {Object<string, Puzzle>} puzzles
 * @property {Object<string, Dialogue>} dialogue
 * @property {{until:string, text:string, clock:string}[]} goals
 *   the current goal is the entry after the last one whose flag `until` is set (the first entry if none is);
 *   clock is the story time to show, "HH:MM"
 * @property {Object<string, {title:string, dialogue:string, text:string[]}>} endings   keys: ENDINGS
 * @property {PlayerDef} player
 * @property {Object<string, EnemyDef>} enemyTypes
 * @property {StalkerDef} stalker
 * @property {{room:string, pos:Vec2, yaw:number, radius:number, walk:number, run:number, followDistance:number}} companion
 * @property {Finale} finale
 * @property {number} exposure                    of the room pictures, in stops
 * @property {Case} case                          act2: the case, before it is dealt; see case.js
 * @property {Notebook} notebook                  act2: what stands in Jhon's sketchbook besides the slips
 * @property {OliviaDef} olivia                   act2: the dachshund who strolls through the house; without it there is none
 * @property {{title:string, questions:{text:string, yes:{label:string}, no:{label:string}}[]}} guestBook   act2: mode sign
 *   Ending may have `room` (the scene plays there: the rules move both men with an event `room` before the dialogue) and
 *   `dancers` {type, pos, yaw}[]: Steeped that dance in it, clip dance, harmless; nobody else is in the room then.
 *
 * @typedef {Object} Room
 * @property {string} name
 * @property {Vec3} size                          inner width (x), depth (y), height
 * @property {{at:Vec2, floor:number}} plan       position of the room's origin on the building plan, for a map
 * @property {[number,number,number,number][]} walls   collision lines x0,y0,x1,y1; unbroken, doors sit on them
 * @property {Solid[]} solids
 * @property {Decor[]} decor
 * @property {Door[]} doors
 * @property {Camera[]} cameras
 * @property {Light[]} lights
 * @property {Vec3} ambient                       linear RGB fill light for live characters
 * @property {number} haze                        share of light that the air scatters per metre
 * @property {string} surface                     stone | wood | carpet | tile | metal; footsteps play step_<surface>
 * @property {string} music                       key of MUSIC
 * @property {string} ambience                    key of AMBIENCE
 * @property {Item[]} items
 * @property {EnemySpawn[]} enemies
 * @property {Interact[]} interact
 * @property {Water[]} water
 * @property {{id:string, model:string, pos:Vec3, yaw:number, when:Condition}[]} [things]   act2: live models (THINGS) that are
 *   there while `when` holds. The view draws them like items, without a glint; they block nothing
 *
 * @typedef {{id:string, prop:string, box:[number,number,number,number], h:number, yaw:number, floor?:number}} Solid
 *   blocks movement; yaw is the direction the front faces. Solids with h > 1.3 also block sight and shots.
 *   floor: height of the floor inside, for scenes that put people into it
 * @typedef {{id:string, prop:string, pos:Vec3, size:Vec3, yaw:number}} Decor
 *   never blocks. size is width, depth, height; the width runs across yaw. If pos lies on a wall line, it is the bottom
 *   centre of the back and the piece sticks out along yaw. Otherwise it is the bottom centre of the footprint.
 * @typedef {{pos:Vec3, color:Vec3, power:number, radius:number, flicker:number}} Light
 *   point light: linear RGB, watts as in Blender, source radius, flicker 0 (steady) to 1 (failing). A matt surface
 *   facing it at distance d sends back albedo * color * power / (4 * PI^2 * d^2), measured in Cycles.
 * @typedef {{box:[number,number,number,number], z:number, drainedZ:number, drainedWhen:Condition}} Water
 *   live water surface drawn by the renderer over a basin that the background shows empty. Sinks from z to drainedZ
 *   over 6 s when the condition comes true; is at drainedZ if it already held when the room was entered
 *
 * @typedef {Object} Door
 * @property {string} id            "<room>_<other room>"
 * @property {string|null} to       room id; null for a door that never opens
 * @property {string|null} toDoor   the matching door in that room
 * @property {Vec2} pos             floor centre, on the wall line; doors are 2.4 m high so that Herr Glocke fits
 * @property {number} yaw           points from the door into this room
 * @property {number} width
 * @property {string} style         wood | double | metal | sluice, act2: lift (folding brass gate, a lit cabin behind it,
 *                                  AUFZUG in the arch) | oak (planks with iron bands: chapel, tower, wine cellar)
 * @property {Lock|null} lock       both sides of a pair have a lock, or neither has
 *
 * @typedef {Object} Lock           unlocking one side unlocks both; see state.doors
 * @property {'key'|'flag'|'bolt'|'blocked'|'lift'} kind
 *   key: opens if keyItems holds `item`. flag: opens if `flag` is set. bolt: always opens from this side.
 *   blocked: cannot be opened from this side.
 *   lift (act2): opens from both sides as soon as `when` holds. It is the only way into act2 that is not bolted from inside:
 *   as long as the rules do not know this kind, the game is the one of 24 December.
 * @property {Condition} [when]     lift
 * @property {string} [item]
 * @property {string} [flag]
 * @property {string} text          shown when it stays shut
 * @property {string} [openText]    shown when it is unlocked
 * @property {string} [sound]       played when it is unlocked
 * @property {boolean} [takes]      the key item is used up
 *
 * @typedef {Object} Camera
 * @property {string} id            backgrounds are bg/<room>_<id>.webp and depth/<room>_<id>.png
 * @property {Vec3} pos
 * @property {Vec3} target
 * @property {number} fov           vertical, degrees; the image is 16:9
 * @property {number} near
 * @property {number} far
 * @property {number} [grade]       stops by which the renderer brightens a picture that came out too dark
 * @property {Vec2[]} zone          polygon. Zones overlap: keep the current camera while the player is still in its
 *                                  zone, otherwise take the first camera in the list whose zone holds the player.
 *                                  An empty zone marks a close shot that only dialogues cut to.
 *
 * @typedef {{id:string, type:string, count:number, pos:Vec3, effect?:Effect, hangs?:number}} Item
 *   lies at pos under a small glint until taken; hangs: on a hook instead, on the wall that faces this yaw.
 *   A weapon comes fully loaded. The effect is applied on pick-up.
 *
 * @typedef {Object} EnemySpawn
 * @property {string} id
 * @property {string} type          key of enemyTypes, and the character model
 * @property {Vec2} pos
 * @property {number} yaw
 * @property {Condition} when       it exists once this holds; tested only while the player is in another room.
 *                                  Dormant and dead Steeped do not block the way
 * @property {'stand'|'down'} pose  down: lies dormant, cannot be hurt and hurts nobody until it wakes
 * @property {Condition} [wake]     only for pose down: rises `delay` seconds after this holds; [] means WAKE_DISTANCE
 * @property {number} [delay]
 *
 * @typedef {Object} Interact       the nearest usable one within its radius (plan view) wins; ties go to list order
 * @property {string} id
 * @property {'note'|'look'|'talk'|'trigger'|'use_item'|'puzzle'|'save'|'storage'|'stove'|'board'|'clock'|'sign'} kind
 *   act2: clock: the Midnight Clock, opens mode accuse. sign: the guest book, sends `keep` and opens mode sign; not once the car runs
 * @property {string} label         shown in the prompt
 * @property {Vec3} pos
 * @property {number} radius
 * @property {Condition} when
 * @property {InteractData} data
 *
 * @typedef {Object} InteractData   talk, trigger and use_item work once: they set flag "done:<interact id>"
 * @property {string} [note]        note: note id
 * @property {string} [text]        look: what Jhon says. use_item: shown while the item is missing
 * @property {string} [picture]     act2, look: name of a picture in assets/ours that is shown from near by, with the text beneath it
 * @property {boolean} [rings]      talk: a telephone; rings every PHONE_RING_SECONDS until answered
 * @property {string} [item]        use_item: key item needed in state.keyItems
 * @property {string} [puzzle]      puzzle: puzzle id; not usable once solved
 * @property {boolean} [song]       act2, save: the log of this radio can also play their song, see the command `radio`
 * @property {Effect} [effect]      talk, use_item: on use. trigger: as soon as the player is within the radius
 */

/**
 * @typedef {Object} ItemDef
 * @property {'weapon'|'ammo'|'heal'|'herb'|'tea'|'key'} kind   key items go to state.keyItems, take no slot, cannot be stored
 *   or dropped; herbs go to state.tea.herbs
 * @property {string} name
 * @property {string} text
 * @property {number} stack        most in one slot
 * @property {number} [heal]       heal: hit points given back
 * @property {string} [sound]      heal: when it is used; without it heal_<item>
 * @property {WeaponDef} [weapon]
 *
 * @typedef {Object} WeaponDef
 * @property {string|null} ammo    ammo item id
 * @property {number} mag          rounds it holds
 * @property {number} damage       per hit, at up to half of `range`; falls to 50 % at full range
 * @property {number} range
 * @property {number} spread       half angle in which it can hit, radians; the shotgun hits everyone inside it
 * @property {number} cooldown     seconds between shots
 * @property {number} reload       seconds
 * @property {boolean} stuns       one hit stuns Herr Glocke
 * @property {string} sound
 * @property {string|null} reloadSound
 *
 * @typedef {{hp:number, walk:number, run:number, back:number, limp:number, turn:number, radius:number, limpBelow:number}} PlayerDef
 *   speeds in m/s, turn in rad/s; below limpBelow hit points he limps
 * @typedef {{name:string, hp:number, walk:number, lunge:number, reach:number, bite:number, sight:number, radius:number}} EnemyDef
 *   lunge: speed; reach: distance at which it lunges; bite: damage; sight: notices the player within this distance
 *
 * @typedef {Object} StalkerDef    Herr Glocke; he cannot die
 * @property {number} radius
 * @property {number} walk
 * @property {number} damage       chain swing
 * @property {number} reach
 * @property {number} stunDamage   damage taken since the last stun that stuns him
 * @property {number} stunSeconds
 * @property {number} roomSeconds  time he takes to cross a room the player is not in
 * @property {string[]} safeRooms  he never enters these while he roams; if the player goes there he turns away
 * @property {{room:string, flag:string, door:string}} intro   when the flag is set he comes in through that door
 *
 * @typedef {Object} Finale        runs from flag car_started; the station door stays shut meanwhile
 * @property {string} room
 * @property {number} powerSeconds after this, car_ready is set and boarding opens
 * @property {number} boardSeconds after car_ready; when it runs out, ending "late" plays
 * @property {number} stalkerAt    he comes in through `stalkerDoor`
 * @property {string} stalkerDoor
 * @property {Vec2} panelPos       where Christoph works
 * @property {number} panelYaw
 * @property {string} doorText     shown when the player tries to leave
 * @property {{at:number, effect:Effect}[]} beats   seconds after car_started
 * @property {Effect} readyEffect
 */

/**
 * @typedef {Object} Puzzle
 * @property {'dials'|'valves'|'bells'} kind
 * @property {string} title
 * @property {string} prompt
 * @property {string[]} labels       dials, valves, bells: one per control, left to right
 * @property {number[]} start        dials, valves: first values; bells: []
 * @property {number[]} solution     dials: mark index each. valves: turns each. bells: label indices in striking order
 * @property {string[]} clues        note ids that together give the answer
 * @property {string} wrong          text after a wrong try
 * @property {Effect} effect         applied when solved
 * @property {string[]} [marks]      dials: names of the marks, low to high
 * @property {number[]} [temps]      valves: degrees of each supply; mix = sum(turns*temp)/sum(turns)
 * @property {number} [max]          valves: most turns of one valve. act2: dials without `marks` show the numbers 0 to max
 * @property {number} [target]       valves: degrees wanted
 * @property {number} [total]        valves: sum of turns wanted
 * @property {string[]} [sounds]     bells: sound of each
 *
 * dials, valves: command `set` changes one, `confirm` tests all. bells: `strike` adds one; the fourth tests the order
 * and a wrong order clears the values.
 *
 * @typedef {Object} Dialogue
 * @property {boolean} pause         true: mode 'dialogue', advanced with `next`. false: the game runs on and one
 *                                   `subtitle` event per line follows, SUBTITLE_SECONDS apart
 * @property {string} [camera]       camera id in the current room to cut to
 * @property {Object<string, [number,number,number]>} [stage]  jhon | christoph | glocke: x, y, yaw to stand at
 *                                   act2: also `guilty`. christoph is left alone here while he is not with Jhon
 * @property {boolean} [offstage]    act2: a cutaway; nobody is drawn while it runs
 * @property {Line[]} lines
 * @typedef {{who:'jhon'|'christoph'|'', portrait:string|null, text:string, anims?:Object<string,string>}} Line
 *   act2: `who` may be a person of world.case; the name is that of the option, the portrait one of CASE_PICTURES
 *   who '' is narration. anims: clip per character from this line on
 */

/**
 * act2. The case, the same data every night; case.js deals from it. All texts are ready to show, in both languages.
 * @typedef {Object} Case
 * @property {{id:'who'|'tool'|'place', title:string, options:Option[]}[]} columns   three columns of six, in this order; also
 *                                   the three brass rings from top to bottom
 * @property {Fact[]} facts          nine; three to a column, in the order of Option.facts
 * @property {Spot[]} spots          fourteen places for the nine slips
 * @property {{rooms:string[], slips:number[]}} old   how many slips lie in the rooms of the first part, drawn from the list
 * @property {{label:string}} slip   the prompt at every slip
 * @property {{at:string, blackout:number, wakes:string[], wrong:Effect, right:Effect, alone:Effect, together:Effect}} clock
 *   at: the interaction. A wrong accusation: `wrong`, the light goes for `blackout` seconds, and the n-th one sets wakes[n - 1]
 *   if there is one: one of the dancers on the floor wakes on that flag. After the last of them it is only the fright.
 *   The right one: `right`, then the dialogue of the guilty person (Option.dialogue), then `alone` or, with Christoph
 *   following, `together`. From flag case_solved on every Steeped in the house is dead and none is added, except the enemy of type
 *   guilty in this room, who is there at once although Jhon is, too; and Herr Glocke is absent until the finale.
 * @property {{start:Effect, guiltyAt:number, guilty:{pos:Vec2, yaw:number}, beats:{at:number, effect:Effect}[], taken:Effect}} finale
 *   With case_solved the finale runs with these beats instead of world.finale's; seconds, stalkerAt and readyEffect stay.
 *   start replaces the dialogue of the control desk. guiltyAt: the guilty one comes in through the station door, up again
 *   whatever happened in the ballroom. At stalkerAt Herr Glocke comes in, looks at nobody but the guilty one, takes the mask
 *   (`taken`, sound glocke_takes, clip carried) and leaves by the same door; Jhon cannot be hurt by either from then on.
 *
 * @typedef {{id:string, name:string, facts:(0|1)[], text:string, role?:string, mask?:string, color?:string, dialogue?:string}} Option
 *   text: what the house book says; the notebook shows it when the name is chosen. role to dialogue: persons only.
 * @typedef {{id:string, column:string, title:string, yes:Wording, no:Wording}} Fact
 * @typedef {{label:string, means:string, text:string}} Wording
 *   text: the slip, read like a note. means: what Jhon notes of it. label: the property in two or three words; beside a name
 *   that is struck out stands the label that this name has: "Adele Wimmer: does not smoke".
 * @typedef {{id:string, room:string, pos:Vec3, step:string, always?:boolean}} Spot
 *   a slip lies at pos like an item (model slip, silver glint) and is reached like one (ITEM_REACH), from the moment he has the notebook on,
 *   in both parts of the house. step: the words of the help for it, "<room>: ...". always: a slip lies here every night
 */

/**
 * act2. Olivia, see olivia.js. She has no name in any text, no prompt and no hint.
 * @typedef {Object} OliviaDef
 * @property {string} met                          what Jhon says when he sees her for the first time, an event `message`
 * @property {string} home                         the room in which she usually lies when he comes in
 * @property {Object<string, OliviaPlace[]>} rooms rooms that she visits, and what she likes there. In all others she is never seen
 * @property {Object<string, {pos:Vec2|Vec3, yaw:number, anim:string, tempo?:number}>} scenes   ending -> where she is in its last scene
 * @typedef {{pos:Vec2|Vec3, yaw:number, does:('idle'|'sit'|'lie'|'sleep')[], from?:Vec2}} OliviaPlace
 *   does: one of these. A place on a seat has a height, and `from`: the point on the floor from which she hops up and to which she hops down
 */

/**
 * act2. Jhon's sketchbook, a Christmas present from Christoph. He has it from the moment he first steps out of the lift (hasNotebook() in
 * evidence.js), and it holds the case and nothing else. Apart from the dedication everything in it is by Jhon.
 * @typedef {Object} Notebook
 * @property {string} dedication     on the first page, in Christoph's hand; it is English in every language. Under it stands "C."
 * @property {{id:string, text:string}[]} journal   Jhon's lines; the id is the test: once it holds, the line is written: "flag", "read:<note>"
 *                                   or "visited:<room>". A found slip is a line of its own, `means` of its fact
 */

/**
 * The whole game as plain JSON; this is also the save file.
 * @typedef {Object} GameState
 * @property {number} version        STATE_VERSION
 * @property {'relaxed'|'normal'|'hard'} [difficulty]   see difficulty.js; missing in older saves, which are relaxed
 * @property {number} rngState       uint32; the only source of randomness
 * @property {number} time           seconds spent in mode play
 * @property {string} mode           one of MODES
 * @property {string} room
 * @property {string} camera         camera id within the room
 * @property {string} music          key of MUSIC that should be playing
 * @property {Player} player
 * @property {Companion} companion
 * @property {Enemy[]} enemies       every enemy that exists, in all rooms, the dead included
 * @property {Stalker} stalker
 * @property {(Slot|null)[]} inventory   INVENTORY_SLOTS long
 * @property {Slot[]} storage        the trunk; no limit
 * @property {string[]} keyItems
 * @property {string[]} notes        read notes, oldest first
 * @property {string[]} visited      rooms he has been in, for the floor plan
 * @property {Object<string, true>} flags
 * @property {Object<string, true>} taken          ids of items picked up
 * @property {Object<string, boolean>} doors       door id: true if unlocked
 * @property {Object<string, {values:number[], solved:boolean}>} puzzles
 * @property {{kind:'door'|'item'|'interact'|'slip', id:string}|null} prompt   what `use` would do now; act2: slip: id of a Spot
 * @property {{door:string, t:number}|null} transition   mode door; t runs from 0 to DOOR_SECONDS
 * @property {{id:string, line:number}|null} dialogue    running pausing dialogue
 * @property {{id:string, line:number, t:number}|null} subtitles   running non-pausing dialogue
 * @property {{herbs:Object<string, number>, brewed:string[], effects:Object<string, number>}} [tea]   see brewing.js
 * @property {{now:string|null, left:number, pause:number, over:string[]}} [hints]   help with the buttons, see hints.js
 * @property {{presses:number[], at:number|null, next:number}} [dial]   the telephone in the office, see dial.js
 * @property {{open:Object<string, number>}} [help]   "What now?", see help.js
 * @property {{due:{type:string, count:number, from:string, wait:number}[], boxes:Object<string, {type:string, count:number}>,
 *   told:boolean}} [supplies]   boxes that come back, see supplies.js
 * @property {string|null} note      open note, mode note
 * @property {string|null} puzzle    open puzzle, mode puzzle
 * @property {{phase:'power'|'board', t:number, kit:{type:string, count:number}[]}|null} finale   t counts up within the
 *                                       phase; kit: what Christoph has thrown over and no pocket has room for yet
 * @property {string|null} ending    one of ENDINGS. Boarding or running out of time sets it and starts
 *                                       world.endings[ending].dialogue; mode ending follows that dialogue
 *
 * act2. All optional: a save without them gets them with its next step, STATE_VERSION stays 2. `doors` and `puzzles` of such a
 * save lack the new ids, and stay that way until they are needed: a door that is missing is open if its lock is null, a puzzle
 * that is missing stands at `start`.
 * @property {CaseState} [case]          missing: deal(world, state.rngState), nothing found. A new night: deal(world, seed), which
 *                                       draws nothing from rngState, so that everything else in the night stays as it was
 * @property {string[]} [journal]        ids of world.notebook.journal and "slip:<fact>", oldest first
 * @property {{fresh:string[], struck:{column:string, option:string, fact:string}[]}} [notebook]   what has been written and struck
 *                                       out since he last had it open; mode notebook shows it being written, `close` empties it.
 *                                       A slip opens the notebook by itself: if fresh ends with "slip:<fact>", its text comes first,
 *                                       and one button later the page. Papers and calls only write; they never open it
 *                                       explain: 'due' until the page "How it is solved" has opened by itself once, then 'read'; teach: it is open
 *                                       on that page now (or on its first page the dedication, if he has not seen it yet)
 * @property {boolean} [radio]           the radio in room 22 plays their song. Off again when he leaves the room, at the end of the night, and
 *                                       when a game is loaded (main.js); the interface sees to it that the title is quiet, too
 * @property {{room:string|null, pos:Vec2|Vec3, yaw:number, anim:string, animTime:number}} [olivia]   model olivia; drawn if room is the current
 *                                       one, at the height pos[2] if there is one. The rest of it is private to olivia.js
 *
 * @typedef {Object} CaseState
 * @property {{who:string, tool:string, place:string}} answer   option ids. The interface must never read it: use found and clue()
 * @property {Object<string, string>} spots      fact id -> spot id. The interface may tell the rooms, never which fact is where
 * @property {string[]} found            fact ids in the order in which he read the slips
 * @property {{who:string|null, tool:string|null, place:string|null}} rings   where the brass rings stand; kept between visits
 * @property {string[]} lit              columns that were right in an accusation: lit, locked, and settled in the notebook too
 * @property {number} wrong              accusations that were not right yet
 * @property {Object<string, string[]>} [marks]   the names that Jhon has struck out himself, per column; he takes them back as he likes.
 *                                       Missing in a save with slips: then what the slips rule out (evidence.js). Never judged by the game
 *
 * @typedef {{type:string, count:number, loaded?:number}} Slot   loaded: rounds in a weapon
 *
 * @typedef {Object} Player          model jhon
 * @property {Vec2} pos
 * @property {number} yaw
 * @property {number} hp
 * @property {string} anim
 * @property {number} animTime       seconds since the clip started; looping clips wrap, others hold the last frame
 * @property {string|null} weapon    equipped weapon id
 * @property {-1|0|1|null} aim       null: not aiming; 1 up, 0 level, -1 down
 * @property {number} busy           seconds until the current action (shot, reload, hurt, take, pickup) ends
 * @property {string|null} heldBy    id of the Steeped holding him
 *
 * @typedef {{room:string, pos:Vec2, yaw:number, anim:string, animTime:number, state:'captive'|'follow'|'panel'}} Companion
 *   model christoph; cannot be hurt
 *
 * @typedef {Object} Enemy           model = type
 * @property {string} id
 * @property {string} type
 * @property {string} room
 * @property {Vec2} pos
 * @property {number} yaw
 * @property {number} hp
 * @property {'dormant'|'idle'|'chase'|'lunge'|'bite'|'hit'|'fall'|'down'|'rise'|'dead'} state   dead shows clip down
 * @property {string} anim
 * @property {number} animTime
 * @property {number} timer          seconds left in the current state
 *
 * @typedef {Object} Stalker         model glocke; drawn only if phase is not 'absent' and room is the current room
 * @property {'absent'|'roam'|'chase'|'finale'} phase
 * @property {string|null} room
 * @property {Vec2} pos
 * @property {number} yaw
 * @property {number} stagger        damage taken since the last stun
 * @property {number} [flares]       how many have stunned him in this game: the more, the longer he stays down
 * @property {'idle'|'walk'|'swing'|'stunned'|'recover'} state
 * @property {string} anim
 * @property {number} animTime
 * @property {number} timer
 */

/**
 * @typedef {Object} Input
 * @property {number} move      -1..1, forward is positive. While aiming: above 0.5 aims up, below -0.5 aims down
 * @property {number} turn      -1..1, positive turns left (counter-clockwise)
 * @property {number} [face]    the way he goes, in radians, instead of `turn`: he turns there at once and walks on as he does (fingers)
 * @property {boolean} run      held. With move < 0 it starts a quick half turn
 * @property {boolean} aim      held
 * @property {boolean} fire     true only in the step in which it was pressed
 * @property {boolean} use      true only in the step in which it was pressed. While heldBy is set, presses struggle free
 * @property {boolean} reload   true only in the step in which it was pressed
 * @property {boolean} [pet]    held: he strokes Olivia, if she is near
 * @property {Command|null} ui  at most one command per step
 * @property {boolean} [hints]  false: the player wants no hints about the buttons
 *
 * act2. A setting of the interface (settings.js), off from the start and not known to the rules: stream: "Live stream", the radio in room 22 plays
 * mus_ours, and the terrace at the end mus_terrace, instead of their own songs.
 * The interface asks main.js for the songs with an action {type:'song', state, track}, see ui/song.js. track: mus_ours | mus_terrace, what to
 * play in place of the song. state: start (the player comes up) | playing (it is heard) | fallback (it is not) | game (never asked) | off.
 * Buttons: `notebook` N, on the controller LB; the same button closes it. LB keeps its meaning in all other screens.
 *
 * @typedef {(
 *   {cmd:'inventory'} |                          play: open the inventory
 *   {cmd:'close'} |                              note, puzzle, inventory, storage: back to play
 *   {cmd:'next'} |                               dialogue: next line
 *   {cmd:'equip', slot:number} |                 inventory: weapon in that slot
 *   {cmd:'use', slot:number} |                   inventory: healing item
 *   {cmd:'reload', slot:number} |                inventory: load that weapon
 *   {cmd:'move', from:number, to:number} |       inventory: swap or stack two slots
 *   {cmd:'drop', slot:number} |                  inventory: throw away ammo or healing; weapons are refused
 *   {cmd:'read', note:string} |                  inventory: open a note from state.notes
 *   {cmd:'store', slot:number} |                 storage: slot into the trunk
 *   {cmd:'take', index:number} |                 storage: out of the trunk
 *   {cmd:'brew', herbs:string[]} |               stove: one of each into a cup
 *   {cmd:'set', index:number, value:number} |    puzzle: dials, valves
 *   {cmd:'confirm'} |                            puzzle: dials, valves
 *   {cmd:'strike', index:number} |               puzzle: bells
 *                                                act2:
 *   {cmd:'notebook'} |                           play: open it, once he has it. notebook: close it, like `close`
 *   {cmd:'radio'} |                              play, in a room whose radio has data.song: turn their song on or off
 *   {cmd:'mark', column:string, option:string} | notebook: strike a name out, or take the mark back; nothing for a lit column
 *   {cmd:'turn', column:string, option:string} | accuse: turn a ring to a name; refused on a lit one
 *   {cmd:'accuse'} |                             accuse: say it; refused while a ring shows no name
 *   {cmd:'yes'} | {cmd:'no'}                     sign: answer the question; `close` is a no
 * )} Command
 *   close: also out of notebook, accuse and sign
 */

/**
 * Every event that step() can return, as {type, ...payload}. Order within a step is the order of happening.
 * Positions are in the current room.
 */
export const EVENTS = {
  sound: 'name: key of SOUNDS, pos: Vec3|null (null is not positional), gain: 0..1',
  music: 'track: key of MUSIC; cross-fade to it',
  room: 'room, door: the door arrived at | null. Sent at half time of mode door; load and draw the new room',
  camera: 'camera: camera id; hard cut',
  mode: 'mode, from: any change of state.mode',
  prompt: 'prompt: new value of state.prompt',
  goal: 'text: the goal changed',
  message: 'text: look texts, a missing item, finale.doorText; shown for a few seconds. act2: picture: shown from near by instead, with the text beneath, see closeup.js',
  subtitle: 'who, portrait, text, seconds',
  dialogue: 'id, line: a line of a pausing dialogue starts',
  dialogue_end: 'id',
  note: 'id: a note was opened',
  pickup: 'id: item placement, or of a box that has come back | null when given by an effect, item, count',
  supplies: 'the first box has come back; once per game, in a quiet moment',
  inventory_full: 'item',
  equip: 'weapon',
  heal: 'item, hp: new value',
  brew: 'tea: item, slot: the pocket it went to',
  brew_failed: 'reason: mixture | herbs | pockets',
  drink: 'tea: item',
  effect_end: 'effects: those that end now, steady | breath',
  locked: 'door, text: show it like a message',
  unlock: 'door, text: show it like a message, item: string|null',
  shot: 'weapon, from: Vec3, to: Vec3, hit: enemy id | "glocke" | null',
  reload: 'weapon',
  enemy_hit: 'id, pos: Vec3, damage',
  enemy_fall: 'id, dead: boolean',
  enemy_rise: 'id',
  player_hurt: 'hp: new value, by: enemy id | "glocke"',
  player_held: 'by: enemy id',
  player_free: '',
  stalker_enter: 'door',
  stalker_stunned: 'seconds, longer: this flare keeps him down longer than the one before',
  stalker_recover: '',
  puzzle_open: 'id',
  puzzle_change: 'id, values',
  puzzle_wrong: 'id, text',
  puzzle_solved: 'id',
  save: 'the radio was used; store JSON.stringify(state)',
  flag: 'flag: newly set',
  finale: 'phase: power | board, seconds: length of the phase',
  dead: '',
  ending: 'ending: one of ENDINGS; show world.endings[ending]',
  // act2
  keep: 'store JSON.stringify(state) as the autosave, without a word; before the guest book is signed',
  journal: 'id, text: Jhon has written a line; the one with id "visited:corridor" says that he has the notebook now',
  slip: 'fact, title, text, means, spot: a slip was found (see clue() in case.js); mode notebook follows in the same step',
  strike: 'column, option, fact: a name is ruled out; one event per name, in the order in which to show them',
  column: 'column, option: one name is left, it glows',
  mark: 'column, option, struck: Jhon has struck a name out, or taken it back; nothing is said about whether it is right',
  accuse: 'right: columns that are lit now, wrong: number of wrong accusations so far. All three right: the case is solved',
  ring: 'column, option: a ring was turned',
  blackout: 'seconds: every lamp of the room is out and flickers back; with calmer pictures it only dims',
  solved: 'who, tool, place: option ids',
  rest: 'ids: Steeped that lie down for good, those of the room first',
  mask: 'by: "ballroom" | "station"; the guilty one is up',
  taken: 'Herr Glocke carries the guilty one away',
  question: 'index: 0 | 1, which question of world.guestBook is asked',
  radio: 'on: their song on the radio in room 22 was turned on or off',
};
