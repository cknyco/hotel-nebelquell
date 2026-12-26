# Make your own

## What you need

| You want to | You need |
|---|---|
| play, change the rules, the screens or a translation | any small web server and [Node](https://nodejs.org) 22 or newer for the tests |
| change a room, a thing or an English text of the story | also Python 3.13 with `bpy` 5.3 (Blender as a module) and NumPy |
| change a sound | also ffmpeg; the scripts use Apple's encoder, so this part wants a Mac |

```
python3.13 -m venv .venv
.venv/bin/pip install bpy==5.3.1 numpy
```

Start the game with `cd web && python3 -m http.server 8640` and open http://localhost:8640. After a change, load the page again.

## A room

Rooms stand in `src/world.py`, those of the second chapter in `src/world_act2_*.py`. Everything is in metres; `[x, y]` begins in one corner, `z` is up.

1. Put something in. A second palm for the winter gallery, among its `solids`:

   ```python
   solid("palm_2", "dead_palm", [13.4, 0, 14.2, 0.8], 2.2, N),
   ```

   The name, what it is, the box on the floor from corner to corner, the height, and where it looks. `dead_palm` is a function in `src/props*.py`; there are more than a hundred to choose from, and a new one is
   a function with the same arguments.

2. Let the architect look at it. He refuses whatever blocks a way:

   ```
   .venv/bin/python src/export.py
   ```

3. Small, quick pictures first, a few seconds each. They land in `build/draft/`:

   ```
   .venv/bin/python src/render.py --draft gallery
   ```

4. When you like it, the real ones, colour and depth for each camera of the room, about a minute each on a Mac:

   ```
   .venv/bin/python src/render.py gallery
   ```

A lamp is one line among the `lights`: place, colour, strength, size, and how much it flickers. The figures in the browser get its light too. A camera is one line among the `cameras`: where it stands, what it looks at,
how wide, and the part of the floor that belongs to it.

## A text

- **What somebody says, a paper, the name of a thing:** the English text stands in `src/world*.py`. Change it there and run `src/export.py`. Then change the same place in `web/data/world.es.json` and `web/data/world.de.json`.
- **A word of the screens:** it stands in the code, in `web/js/ui/`. The English text is also the key in `web/data/ui.es.json` and `web/data/ui.de.json`, so the key changes with it.

```
node --test tests/i18n.test.js
```

names every text without a translation, every translation without a text, and every quotation mark that does not belong into that language.

## A language

Italian, for example:

1. Copy `web/data/ui.es.json` to `web/data/ui.it.json` and `web/data/world.es.json` to `web/data/world.it.json`, and translate the right-hand sides.
2. In `web/js/i18n.js`, add `['it', 'Italiano']` to the end of `LANGUAGES` and `it: 'it'` to `LOCALES`. The title and the settings offer it from then on, and an Italian browser gets it by itself.
3. In `tests/i18n.test.js`, give it an entry at the end of `TRANSLATIONS`: which words may be the same as in English, and which quotation marks it uses.
4. The page before the game has its own few sentences, in `web/index.html`, and its list of languages in `web/front/front.js`.

The signs in the rooms stay German. They are painted on the walls, and it is a German-speaking house.

## A game of your own

The code is yours to take (MIT), and so are rooms, music, sounds and texts if you name where they come from (CC BY 4.0). **Take the two husbands out**: their faces, portraits, paintings, song covers and their book are not free, see
[LICENSE-ASSETS.md](../LICENSE-ASSETS.md). Good places to begin:

| To change | Look at |
|---|---|
| who is played | `src/people.py`, `src/outfits.py`, and the clips in `src/anims_jhon.py` |
| how hard it is | `web/js/sim/difficulty.js` |
| who hunts you, and how | `web/js/sim/stalker.js`, `web/js/sim/steeped.js` |
| the puzzles | `puzzles` in `src/world.py`; the screens are in `web/js/ui/puzzles.js` |
| what the light of the picture does | `web/js/view/relight.js`, `web/js/view/lighting.js` |

In the console of the browser, `__game.step({ move: 1 }, 60)` walks for a second, and `__game.state` is the whole night: change it and see what happens.
