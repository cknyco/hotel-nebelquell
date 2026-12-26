[![A hotel gallery at night. A man stands with his back to us; towards him comes somebody very tall with a cracked bronze bell for a head.](web/front/preview.jpg)](https://cknyco.github.io/hotel-nebelquell/)

# Hotel Nebelquell

### [▶ Play it in the browser](https://cknyco.github.io/hotel-nebelquell/)

[How it began](docs/THE_FIRST_MESSAGE.md) · [How it works](docs/HOW_IT_WORKS.md) · [Make your own](docs/MAKE_YOUR_OWN.md) · [Secrets](docs/SPOILERS.md) · [En español](#en-español) · [Auf Deutsch](#auf-deutsch)

Christmas 2026: Jhon and Christoph, a married couple, are snowed in at a spa hotel in the Alps that has been closed since 1963, and something very tall with a
bronze bell for a head carries Christoph off. You are Jhon, and you have until dawn to bring him home. It is a survival-horror game in the manner of the 1990s, with
fixed cameras, scarce ammunition and dry humour, and almost everything you see and hear in it comes out of the code in this repository.

22 rooms · 6 endings · 54 camera views · English, Spanish and German · nothing to install

## Before you start

- A computer with a keyboard or a controller, or a telephone or tablet held sideways. The browser needs WebGL2. It was made and tested in Chrome.
- **It is loud and it is frightening.** There are sudden, very loud sounds and flashes of light. Turn the volume down before you put headphones on. In the settings you
  find the volumes, captions for sounds, larger text and a calm picture. It is not for children.
- Saved games stay in your browser, on your device.

## Controls

| | Keyboard and mouse | Controller | Fingers |
|---|---|---|---|
| Walk and turn | W A S D or arrows | Left stick | Left thumb: push where he shall go |
| Run | Shift | B | Push further |
| Half turn | Shift and back | B and back | Push the other way |
| Aim, then high or low | right mouse or Q, then forward or back | Left trigger, then left stick | Hold the crosshair, slide up or down |
| Fire | left mouse or Space | Right trigger | Let go of the crosshair |
| Reload | R | X | Tap the crosshair when the weapon is empty |
| Look, take, open | E or Enter | A | The hand |
| Pockets, floor plan | I or Tab, M | Y, View | The small signs at the top left |
| Notebook, once you have it | N | LB | The third of them |
| Pause | Esc or P | Menu | The small sign at the top right |

The game shows each button the first time you need it, and the pause lists them all. If tank steering is not for you, the settings have steering by picture direction.
"New night" asks how hard it shall be.

## How it was made

It began with [one message](docs/THE_FIRST_MESSAGE.md) on the morning of Christmas Eve. The spark was [Daniel Zambrini](https://github.com/Zambrini)'s squirrel:
[Squirrel View](https://github.com/Zambrini/squirrel-view-opus-5-6), a short film made entirely from code. The hotel is built in the same way.
Christoph made it over Christmas together with [Claude](https://claude.com), the AI from Anthropic: he had the idea, decided, and saw at once when a face was not the
right one; Claude wrote the story and the code.

- **154 Python files, 27,419 lines**, describe the house and build it: 22 rooms with 143 pieces of furniture and 108 lamps, 9 figures with 89
  movements. Blender, used as a Python module, turns every camera into one picture and one map of how far away each pixel is.
- **273 sounds**, 64 minutes of them, all synthesised with NumPy: 29 pieces of music, the wind, the bells, every footstep. Not one recording.
- **138 JavaScript modules, 13,994 lines**, are the game in the browser, with WebGL2 and not a single library. 1,366 texts in each language.
- **394 tests**. In them a bot plays whole nights through the same buttons a player has, to all 6 endings.

[How it works](docs/HOW_IT_WORKS.md) follows one room from a line of Python to the screen.

## Run it yourself

On a Mac, double-click `start.command`. On other systems:

```
cd web && python3 -m http.server 8640
```

and open http://localhost:8640. Opening `index.html` as a file does not work. `node --test tests/` runs the tests; it needs Node 22 or newer and nothing else.
How to change a room, a text or a language stands in [Make your own](docs/MAKE_YOUR_OWN.md).

**The code tells everything:** whoever reads it finds every solution, every secret and all 6 endings. Play first, if you still want to be surprised.

| Folder | What is in it |
|---|---|
| `src/` | Python: the house as data, and everything that builds pictures, figures and sounds from it |
| `web/js/sim/` | the rules of the game, without a browser |
| `web/js/view/`, `web/js/ui/` | what one sees: the picture, and the screens over it |
| `web/assets/`, `web/data/` | what was built, and the texts in three languages |
| `tests/` | the tests, and the bot |
| `docs/` | [how it began](docs/THE_FIRST_MESSAGE.md), [how it works](docs/HOW_IT_WORKS.md), [make your own](docs/MAKE_YOUR_OWN.md), [how the parts fit together](docs/DESIGN.md), and [the secrets](docs/SPOILERS.md), with a warning before them |

## What the page contacts

The game sends nothing to anybody and has no accounts, no advertising and no statistics. The page itself comes from GitHub, which
[logs the IP addresses of visitors](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages). A few moments play a song by Jhon & Chris. It
comes from SoundCloud, in SoundCloud's own small player. SoundCloud is contacted when such a song is about to begin, and not before. With "Live stream" in the settings the game plays its
own music there, and SoundCloud is never contacted.

## Credits

- For Jhon, from Christoph, as a Christmas present.
- **Idea and direction:** Christoph.
- **Story, code, pictures, music and sound:** made with Claude.
- **Inspired by** Daniel Zambrini's [Squirrel View](https://github.com/Zambrini/squirrel-view-opus-5-6).
- **Songs:** Jhon & Chris, on SoundCloud.

Hotel Nebelquell is an original work. The hotel, its spring and its staff are invented. Jhon and Christoph are not.

## Licences

- **The code is free for everybody**, under the [MIT licence](LICENSE).
- **The rooms, the music, the sounds and the texts** may be used and changed, also for money, if you name the source: CC BY 4.0.
- **The faces and portraits of Jhon and Christoph, their paintings, song covers and their book are not free.** All rights reserved.

[LICENSE-ASSETS.md](LICENSE-ASSETS.md) says exactly what belongs where. The fonts in `web/assets/fonts/` are under the SIL Open Font License.

## En español

### [▶ Jugar en el navegador](https://cknyco.github.io/hotel-nebelquell/)

Navidad de 2026: Jhon y Christoph, un matrimonio, se quedan atrapados por la nieve en un hotel balneario de los Alpes cerrado desde 1963, y algo muy alto, con una campana de bronce
por cabeza, se lleva a Christoph. Tú eres Jhon, y tienes hasta el amanecer para traerlo a casa. Es un juego de terror y supervivencia como los de los años noventa: 22 salas, 6 finales y
54 cámaras, en español, inglés y alemán.

- En un ordenador con teclado o mando, o en un teléfono o una tableta en horizontal. No hay que instalar nada.
- **Suena muy fuerte y da miedo.** Hay ruidos repentinos y destellos de luz. Baja el volumen antes de ponerte los auriculares. No es para niños.
- Si te atascas: las soluciones y los secretos están en [SPOILERS.md](docs/SPOILERS.md), en inglés y detrás de un aviso.

Christoph lo hizo como regalo de Navidad para su marido Jhon, junto con Claude, la IA de Anthropic, casi todo a partir de código. La chispa fue la ardilla de Daniel Zambrini: *Squirrel
View*, una película hecha por completo con código.

El código es libre para todos (MIT). Las salas, la música, los sonidos y los textos se pueden usar citando la fuente (CC BY 4.0). Las caras y los retratos de Jhon y Christoph, sus cuadros,
sus portadas y su libro, no: todos los derechos reservados.

## Auf Deutsch

### [▶ Im Browser spielen](https://cknyco.github.io/hotel-nebelquell/)

Weihnachten 2026: Jhon und Christoph, ein Ehepaar, sind in einem Kurhotel in den Alpen eingeschneit, das seit 1963 geschlossen ist, und etwas sehr Großes mit einer Bronzeglocke als Kopf
verschleppt Christoph. Du bist Jhon und hast bis zum Morgengrauen Zeit, ihn heimzubringen. Es ist ein Survival-Horror-Spiel nach Art der Neunziger: 22 Räume, 6 Enden und
54 Kameras, auf Deutsch, Englisch und Spanisch.

- Am Computer mit Tastatur oder Controller, oder auf dem Telefon oder Tablet im Querformat. Nichts zu installieren.
- **Es ist sehr laut und unheimlich.** Es gibt plötzlichen Lärm und Lichtblitze. Dreh leiser, bevor du Kopfhörer aufsetzt. Nichts für Kinder.
- Wenn du nicht weiterweißt: Die Lösungen und Geheimnisse stehen in [SPOILERS.md](docs/SPOILERS.md), auf Englisch und hinter einer Warnung.

Christoph hat es als Weihnachtsgeschenk für seinen Mann Jhon gemacht, zusammen mit Claude, der KI von Anthropic, fast ganz aus Code. Der Funke war Daniel Zambrinis Eichhörnchen:
*Squirrel View*, ein Film ganz aus Code.

Der Code ist frei für alle (MIT). Räume, Musik, Geräusche und Texte darfst du mit Quellenangabe verwenden (CC BY 4.0). Die Gesichter und Porträts von Jhon und Christoph, ihre Gemälde,
Cover und ihr Buch nicht: alle Rechte vorbehalten.
