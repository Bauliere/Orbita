# Orbita

[Interactive demo](https://bauliere.github.io/Orbita/) · [Español](README.es.md) · [Download Orbita.owl](https://github.com/Bauliere/Orbita/releases/download/v0.8.0/Orbita.owl)

A 3×3 pixel-art observatory for OmaLauncher by [Bauliere](https://github.com/Bauliere). Explore 29 objects, 13 skies and 18 phenomena in version 0.8.0.

![Earth, Saturn, Kepler-186 f, Kepler-16b, TOI-700 d and the Pillars of Creation](docs/atlas.png)

## Android

With OmaLauncher installed, open the demo on Android, tap **Open in OmaLauncher** and review the import. If the browser blocks long links, download the widget and copy it to `~/.config/omalauncher/widgets/orbita.owl` in the launcher's Linux environment. Requires OWL 24. Android 13+ with runtime shaders supports animated skies. Earlier versions display stills.

- Drag the object directly on the tile. Hold still to pause rotation. A tap recenters the view and replays the title.
- Tap the counter, choose an **Object** and go back home. The selection stays until you change it. Under **Skies**, choose a backdrop for each object or shuffle skies at 05:00 and when you switch objects.
- Tap the time, temperature or date for the corresponding app. If no weather app is found, the temperature opens settings.
- The web demo has a **Next** button and sample weather. Spanish devices get Spanish text. All other languages default to English.

## What to look for

Choose **Kepler-16b** or **Sirius A** to see the **stellar syzygy**. Try it under **Phenomena** on the web or **Settings** in the widget. The **Constellations** sky traces Cassiopeia, Orion and the Big Dipper. The [allowed phenomena](src/phenomena.json) follow the selected object.

Four exoplanets join the collection. Look for the copper tones of TRAPPIST-1 e, turquoise shores on Kepler-186 f, incandescent bands on WASP-76 b and clouds on TOI-700 d. These surfaces are artistic interpretations. Orbital periods come from the [sourced catalogue](src/catalog.json). Sizes are compressed and sky charts are decorative.

## Privacy

The widget stores your selected object, sky preferences and optional city locally. It uses the launcher's battery, saver, alarm, clock and installed apps for animation and shortcuts. Every 30 minutes it requests temperature from wttr.in by IP estimation, or sends a city if set. Choosing location sends coordinates rounded to one decimal place after permission. All weather requests expose your IP to wttr.in. The web preview uses browser local storage with no GPS access, weather requests or analytics scripts.

## Build and checks

Use Python 3.11+ with NumPy, Pillow and skia-python 144.1. The full build compiles the shared shader, renders compatibility images and writes a single OWL file, store translation and standalone HTML with the compressed widget and a WebGL 2 shader.

```sh
python -m pip install numpy Pillow skia-python==144.1
python src/build.py
java -jar /path/to/owl.jar check widgets/bauliere/orbita/widget.owl
python tests/state.py /path/to/owl.jar
node tests/web.cjs
```

Always run the full build on the first pass and after changing the artwork or catalogue. For subsequent text or UI edits, `python src/build.py --quick` reuses cached stills.

Use JDK 17 and the [official OWL checker](https://github.com/SimonSchubert/omarchy-widgets/tree/main/tools). Browser tests use playwright-core with Edge by default, or set CHANNEL to an installed Chromium channel. The Java host simulates Android inputs. Check real intents, power use and driver support on a device before submitting to the store.

The gallery uses the same shader as the widget. Run `node src/gallery.cjs` with `playwright-core` and `@napi-rs/canvas` installed to capture tiles with sample weather and the palettes in `src/themes.json`.

## Credits

Based on [Globe by @tuchnyak](https://github.com/SimonSchubert/omarchy-widgets/blob/main/widgets/tuchnyak/globe/widget.owl), including the map, solar calculations and gesture concept. Earth texture credits include Natural Earth, NASA Blue Marble and nighttime lights. Additions by Bauliere. [MIT license and notices](LICENSE). Instagram [@Bauliere_](https://www.instagram.com/Bauliere_/).
