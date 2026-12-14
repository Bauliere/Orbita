# Orbita

[Interactive demo](https://bauliere.github.io/Orbita/) · [Español](README.es.md) · [Download Orbita.owl](https://github.com/Bauliere/Orbita/releases/download/v0.7.0/Orbita.owl)

A 3×3 pixel-art observatory for OmaLauncher by [Bauliere](https://github.com/Bauliere). Explore 25 destinations, 12 skies and 17 phenomena. Version 0.7.0 is available for testing.

![Three nebulae, the black hole, magnetar and four exoplanets in the browser preview](docs/atlas.png)

## Android

With OmaLauncher installed, open the demo on Android, tap **Open in OmaLauncher** and review the import. If the browser blocks long links, download the widget and copy it to `~/.config/omalauncher/widgets/orbita.owl` in the launcher's Linux environment. Requires OWL 24. Android 13+ with runtime shaders supports animated skies. Earlier versions display stills.

- Start on Earth. The first visible visit after 05:00 local time advances the itinerary one stop, even if you missed several days. The route covers all 25 destinations before repeating, including the Ring Nebula, Pillars of Creation and Crab Nebula.
- Tap the counter for the atlas. Manual selections last until 05:00. You can pin a destination, unpin it or resume the route.
- Tap the sky to open the observatory. Drag to spin, tap to recenter or replay the arrival. The logbook records first visits and spontaneous sightings. Manual simulations stay out of the logbook.
- Tap the local time, temperature and date for the corresponding apps. App detection depends on the device. If no weather app is found the temperature opens settings.
- Spanish phones get Spanish text. Other languages default to English. The web demo also has a language switch, mock temperature and a Next day simulator. Progress is separate.

## Choose a backdrop

Tap the counter and open **Atlas → Skies**. Each destination remembers its own backdrop. Choose Solar System, Milky Way, Orion, Helix, Lagoon, Spiral galaxy, Star cluster, Deep space, Violet veil, Copper dust, Sombrero Galaxy or Emerald Bubble.

Tap **Shuffle both** once for a surprise destination and sky. **Shuffle skies** then picks a new backdrop whenever the day or destination changes. Your saved choices and daily route stay intact. To stop shuffling, choose a sky or tap **Default**. The latter restores this destination’s original sky.

## Observations

Both spontaneous sightings and manual simulations follow the [list of phenomena for each destination](src/phenomena.json). Look for dust storms on Mars, accretion flares at the black hole and light echoes in the nebulae. Changing the backdrop leaves these possibilities unchanged.

Earth’s light uses a solar approximation. The Moon uses a mean phase cycle. The framing compresses size differences. The skies are artistic backdrops, unsuitable for star navigation. Phenomena and exoplanet surfaces are artistic interpretations. The magnetar and black hole represent classes of objects. [Catalogue with sources](src/catalog.json).

## Privacy

The widget stores its itinerary, optional city and journal locally. It uses the launcher's battery, saver, alarm, clock and installed apps for animation and shortcuts. Every 30 minutes it requests temperature from wttr.in by IP estimation, or sends a city if set. Choosing location sends coordinates rounded to one decimal place after permission. All weather requests expose your IP to wttr.in. The web preview uses browser local storage with no GPS access, weather requests or analytics scripts.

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
