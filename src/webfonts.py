"""Fetches the free fonts that stand in where a Mac's own fonts are missing from Google Fonts, and cuts them down to web/assets/fonts.

Usage: python src/webfonts.py          needs fonttools and brotli, and the internet; not part of make.sh, the results are in the repository.

    Mac                   stands in             why this one
    DIN Alternate         Barlow Bold           after the same road signs, and made for screens
    Cochin                Sorts Mill Goudy      low x-height, long ascenders, a true italic, and of the same years
    Noteworthy            Itim                  upright and round, written with a marker, dark enough for the small lines of the notebook
    American Typewriter   Cutive                a typewriter whose letters have different widths, with round ends

All are under the SIL Open Font License; the licences lie beside the results. A cut font counts as a changed one and may not keep a reserved
name, so all have names of their own. The browser never asks Google for anything. tools/fonts.html compares them with the Mac's fonts.
"""
import io
import json
import pathlib
import urllib.parse
import urllib.request

from fontTools import subset
from fontTools.ttLib import TTFont

OUT = pathlib.Path(__file__).resolve().parent.parent / "web/assets/fonts"
FONTS = [("sign", "Barlow", "Barlow-Bold.ttf", "Bold"),
         ("print", "Sorts Mill Goudy", "SortsMillGoudy-Regular.ttf", "Regular"),
         ("print-italic", "Sorts Mill Goudy", "SortsMillGoudy-Italic.ttf", "Italic"),
         ("hand", "Itim", "Itim-Regular.ttf", "Regular"),
         ("typed", "Cutive", "Cutive-Regular.ttf", "Regular")]
# all of Latin-1, which holds every letter of Spanish and German, and the signs of good typesetting; the same list as in web/js/ui/css/base.css
LETTERS = [*range(0x20, 0x7F), *range(0xA0, 0x100), *map(ord, "\u2013\u2014\u2018\u2019\u201a\u201c\u201d\u201e\u2022\u2026\u2039\u203a\u20ac")]
MUST = "ñÑáéíóúÁÉÍÓÚ¿¡äöüÄÖÜß“”„‘’«»–…"


def read(url):
    with urllib.request.urlopen(url, timeout=60) as answer:
        return answer.read()


def fetch(family):
    """name -> bytes of every file of a family: the fonts and the licence."""
    text = read("https://fonts.google.com/download/list?" + urllib.parse.urlencode({"family": family})).decode()
    manifest = json.loads(text[text.index("{"):])["manifest"]
    files = {f["filename"].split("/")[-1]: f["contents"].encode() for f in manifest["files"]}
    return files, {f["filename"].split("/")[-1]: f["url"] for f in manifest["fileRefs"]}


def cut(data, name, style):
    font = TTFont(io.BytesIO(data))
    cmap = font.getBestCmap()
    if "one.lining" in font.getGlyphOrder():                  # figures as tall as capitals: a code must be easy to read
        lining = {i: f"{cmap[i]}.lining" for i in range(ord("0"), ord("9") + 1)}
        for table in font["cmap"].tables:
            table.cmap.update({i: g for i, g in lining.items() if i in table.cmap})
    options = subset.Options(layout_features=["kern", "liga", "mark", "mkmk", "ccmp", "locl"], name_IDs=[0, 1, 2, 4, 6, 13, 14], notdef_outline=True, hinting=False,
                             drop_tables=[*subset.Options._drop_tables_default, "FFTM"])
    cutter = subset.Subsetter(options)
    cutter.populate(unicodes=LETTERS)
    cutter.subset(font)
    family = f"Nebelquell {name.split('-')[0].capitalize()}"
    for record in list(font["name"].names):
        new = {1: family, 2: style, 4: f"{family} {style}", 6: f"{family}-{style}".replace(" ", "")}.get(record.nameID)
        if new:
            record.string = new
    lost = [c for c in MUST if ord(c) not in font.getBestCmap()]
    assert not lost, f"{name} has no {' '.join(lost)}"
    font.flavor = "woff2"
    font.save(OUT / f"{name}.woff2")
    print(f"{name}.woff2: {(OUT / f'{name}.woff2').stat().st_size} bytes, {len(font.getBestCmap())} characters")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, family, file, style in FONTS:
        texts, urls = fetch(family)
        cut(read(urls[file]), name, style)
        (OUT / f"{name.split('-')[0]}-OFL.txt").write_bytes(texts["OFL.txt"].replace(b"\r\n", b"\n"))
