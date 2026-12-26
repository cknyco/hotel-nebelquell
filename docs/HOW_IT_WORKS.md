# How it works: from a line of Python to a room on the screen

There is no level editor behind Hotel Nebelquell, no model that somebody has shaped by hand and no recorded sound. There are scripts. This page follows one room, the winter
gallery, through all of them.

![Four steps of one camera: the lines in the script, the picture that Blender makes, the depth of every pixel, and the running game](room.jpg)

## 1. The house is data

`src/world.py` describes each room in metres: its size, what stands in it, where the doors, lamps and cameras are, what lies about and who waits there. This is a lamp behind a frozen
window, and that is all there is to it:

```python
light([5.9, 3.8, 2.2], SNOW, 95, 0.7),
```

The same goes for the whole house: 22 rooms, 143 pieces of furniture, 108 lamps, 54 cameras, 17 papers to read and 260 spoken lines.

`src/export.py` turns this into `web/data/world.json`. Before that it plays the architect who does not trust anybody: Can every place be reached, with room for a man to pass? Does every
place on the floor belong to a camera? Is there enough ammunition, and not too much? Can the night be finished in every order of doing things? If not, it says so and writes nothing.

## 2. Blender takes the pictures

`src/sets.py` builds the room. Every piece of furniture is a small Python function that puts boxes, curves and lathe shapes together (`src/props*.py`), and every material, from walnut to lime
crust, is worked out by a formula (`src/mats*.py`). There are no photographs in it. Then `src/render.py` goes from camera to camera with Blender's Cycles, 1280 x 720 pixels with up to 160
samples each, and writes two files:

- a **colour picture**, `web/assets/bg/gallery_c2.webp`
- a **depth picture**, `web/assets/depth/gallery_c2.png`: how far away every single pixel is, with 65,536 steps, the high byte in red and the low byte in green

Three cameras look different later in the night and have a second pair, so there are 57 of each. One camera takes a Mac about a minute, and all colour pictures together have less than 7 MB.

## 3. The people are grown

`src/chars.py` does not build bodies out of triangles, but out of distances: a formula says for every point in space how far it is from the skin, and formulas can be added, smoothed and cut.
Where the distance is zero, there is the surface. Clothes are the same formula a little further out. A skeleton of up to 48 bones goes in, and the movements are written as code too: 9 figures, 89
movements, between 23,000 and 76,000 triangles each.

The heads of the two husbands were made after drawings of them, compared with these again and again, front, side and three-quarter. The portraits in the conversations are cut from those drawings; the full drawings are private and not here, which is why
the two figures cannot be built again from this repository. Everybody else can.

## 4. All sound is arithmetic

`src/audio.py` and its neighbours make 273 files, 64 minutes, with nothing but NumPy: strings, reeds, a spa band behind three walls, wind in a chimney, bare wet feet on tiles. The great
bell is a sum of partials that do not quite agree with each other, which is what makes it sound like bronze. The music of the introduction is one waltz in several layers that start on the same
sample; each page only sets how loud each of them is.

## 5. The browser puts it together

`web/js/` is plain JavaScript with WebGL2, 138 small modules and no library. Per picture it does this:

1. The colour picture of the camera goes on the screen, and **the depth picture goes into the depth buffer**. From then on the graphics card believes that the furniture is really there: whoever
   walks behind a table is hidden by it.
2. Figures are drawn into it, lit by the same lamps that Blender had, with shadows that fall on the floor of the picture (`web/js/view/relight.js`). A swinging lamp or the flash of a shot
   changes the light of the picture itself.
3. Water, snow, mist, breath in the cold, and a last grade over everything.

The rules of the game (`web/js/sim/`) know nothing of all this. They take what is pressed, sixty times a second, and return what has happened. The same start and the same presses give the same night, to the last
splinter. That is also why they run without a browser.

## 6. A bot proves it

`node --test tests/` runs 394 tests. In the longest of them a bot plays whole nights, skilled and clumsy, on every difficulty, to each of the 6 endings. It has to use the
same buttons as you. Others press random keys and look whether anybody gets stuck, solve all 216 cases of the second chapter from the evidence alone, check that each of the 1,366 texts exists in every
language, and that head and chest stay ten centimetres out of the furniture.

## The line

A visitor should not wait for a house that he has not entered yet. `web/js/line.js` keeps an order: first Jhon and the first room, then the music under it, then everybody else while the introduction runs. Opening a door puts
its room in front. On a line of 12 Mbit/s the title can be used in under a second, and the first room stands ready after about five.

More about files and formats: [DESIGN.md](DESIGN.md). To change something yourself: [MAKE_YOUR_OWN.md](MAKE_YOUR_OWN.md).
