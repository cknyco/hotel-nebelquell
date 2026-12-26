#!/bin/zsh
# Rebuilds Hotel Nebelquell in web/ from nothing but the code in src/ and the six pictures in anchors/.
# The public version has no anchors/: without them the portraits, Jhon and Christoph stay as they are in web/, and everything else is built.
# Needs: a Python 3.13 with bpy 5.3 and numpy (path in $PY), ffmpeg with Apple's AAC encoder, and Node 24 for the tests.
set -e
cd "${0:A:h}"; PY=${PY:-$PWD/.venv/bin/python}
mkdir -p build web/data

# 1. the world: rooms, cameras, items, text, checked for dead ends before anything is built from it
#    Spanish and German are in web/data/world.*.json and ui.*.json, written by hand; the tests name every text that has none.
$PY src/export.py

# 2. people and things: portraits from the anchors, all figures with their clips, then every item in one file with its
#    picture for the pockets: weapons, keys, and the herbs, teas and Christmas food of src/provisions3d.py
$PY src/portraits.py
$PY src/chars.py
$PY src/items3d.py
#    Jhon's pencil drawings for the notebook of the second part
$PY src/sketches.py

# 3. sound: music, room beds and effects, the stove and the tea among them (src/foley_tea.py), then a check of every file
$PY src/audio.py
$PY src/olivia_sound.py
$PY src/audio_check.py

# 4. rooms: a colour and a depth picture for each of the 54 cameras (about a minute each; can be stopped and resumed)
#    Finished pictures are kept. After a change to a room render it again by name: $PY src/render.py lobby baths_c2
$PY src/render.py

# 5. proof: every file is there, and a bot plays the game to all its endings
node --test tests/

print "\nTo play: ./start.command"
