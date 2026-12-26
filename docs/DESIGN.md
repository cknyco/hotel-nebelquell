# How the parts of Hotel Nebelquell fit together

`src/world.py` and the modules that belong to it are the single source of truth. Everything in `web/data` and `web/assets` is built from them, and the
browser part only reads what was built. The drawings in `anchors/`, after which the heads of Jhon and Christoph were made, are private and
not in this repository; only the portraits that are cut from them are, in `web/assets/portraits/`.

## Architecture

Build time: Python 3.13 with `bpy` and NumPy only. Run time: plain ES modules and WebGL2, **zero dependencies**.
Units are metres, z up, right-handed, in Blender and in the browser alike. Each room has its own origin; floors are z = 0.
Yaw 0 faces +x and grows counter-clockwise.

```
src/world.py     single source of truth: rooms, walls, doors, props, cameras, lights, items, enemies, notes
src/export.py    world.py -> web/data/world.json, with validation
src/meshlib.py   NumPy mesh helpers        src/bl.py      thin Blender layer
src/mats.py      procedural shaders        src/props.py   furniture and fittings
src/sets.py      builds one room           src/render.py  renders every camera: colour and depth
src/chars.py     bodies, heads, clothes    src/rig.py     skeleton and weights
src/anims.py     animation clips           src/charfile.py writes the character files
src/audio.py     all sound                 src/portraits.py crops from anchors/

web/js/sim/*     pure game rules, no DOM, no WebGL, runs in Node
web/js/view/*    WebGL2 renderer           web/js/ui/*    HUD, menus, dialogue, puzzles
web/js/audio.js  web/js/input.js  web/js/save.js  web/js/main.js
web/js/touch.js  gestures of the fingers, no DOM; web/js/ui/touchpad.js draws the signs, touchplace.js places them, no DOM
web/js/ui/touchhud.js  the display for fingers in place of hud.js; touchline.js  its one line of text, no DOM
web/js/phone.js  no zoom, awake, whole screen     web/js/quality.js  what the light level leaves out
web/js/line.js  the order in which files are fetched
```

Each file has one job and should stay under about 300 lines. No speculative options and no unused abstractions.

## Contracts

**world.json**: `{start, rooms:{id:{name, size, walls:[[x0,y0,x1,y1]], solids:[{id,box:[x0,y0,x1,y1],h}], doors:[{id,to,toDoor,
pos,yaw,width,lock}], cameras:[{id,pos,target,fov,near,far,zone:[[x,y]...]}], lights:[{pos,color,power,radius,flicker}],
ambient, items:[{id,type,count,pos,hangs?}], enemies:[{id,type,pos,yaw,when}], interact:[{id,kind,pos,radius,data}]}},
items, notes, puzzles, dialogue}`. Camera zones cover every walkable point of the room. `fov` is vertical, in degrees.

**Backgrounds**: `web/assets/bg/<room>_<cam>.webp`, 1280 x 720, display-referred sRGB.
**Depth**: `web/assets/depth/<room>_<cam>.png`, 1280 x 720, 8-bit RGB, no colour management. Planar view depth d is
`t = (d - near) / (far - near)`, 16 bits, high byte in R, low byte in G.
The browser writes it to `gl_FragDepth`, so live characters pass behind furniture.

**Characters**: `web/assets/chars/<name>.json` and `.bin` (little endian) and `<name>.webp` (albedo atlas).
JSON: `{vertexCount, indexCount, bones:[{name,parent,inverseBind:[16]}], attributes:{position,normal,uv,joints,weights:{offset}},
indices:{offset}, clips:{name:{fps,frames,loop,offset}}}`. position f32x3, normal f32x3, uv f32x2, joints u8x4,
weights u8x4 normalised, indices u32. Clip data is f32, per frame, per bone: local translation xyz, quaternion xyzw.
Matrices are column-major. Characters face +x with feet at the origin.

| name | clips |
|---|---|
| jhon | idle walk run back aim aim_up aim_down shoot reload knife hurt grabbed limp pickup die hug |
| christoph | wait idle walk run hug |
| steeped_a steeped_b steeped_c | idle shamble lunge bite hit fall down rise |
| glocke | idle walk swing stunned recover |

**The line**: pictures, figures and sounds are fetched through `web/js/line.js`, which keeps an order: first Jhon, the things and the first room, then the music
under it, then everything else. The published version has each figure's `.bin` a second time as `.bin.gz`; `data-packed` on the page tells the game so.

**Audio**: `web/assets/audio/<name>.m4a`, listed in `web/assets/audio/index.json` as `{name:{loop,gain,bus}}`.

**Simulation**: `createGame(world, seed)` returns a JSON-serialisable state. `step(world, state, input, dt)` advances it at a
fixed 60 Hz and returns events (`{type, ...}`) that the view, UI and audio react to. The same state is what gets saved.
Randomness comes only from the seed in the state. `input` is `{move, turn, run, aim, fire, use, reload, pet, ui}`.

