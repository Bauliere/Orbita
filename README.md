# Orbita

[Interactive demo](https://bauliere.github.io/Orbita/) · [Español](README.es.md) · [Download Orbita.owl](https://github.com/Bauliere/Orbita/releases/download/v0.5.0/Orbita.owl)

A different sky each morning. A 3×3 pixel-art observatory for OmaLauncher by [Bauliere](https://github.com/Bauliere). Version 0.5.0 is a preview, pending device testing before store submission.

![The black hole, magnetar and four exoplanets in the browser preview](docs/atlas.png)

## Android

With OmaLauncher installed, open the demo on Android, tap **Open in OmaLauncher** and review the import. If the browser blocks long links, download the widget and copy it to `~/.config/omalauncher/widgets/orbita.owl` in the launcher's Linux environment. Requires OWL 24. Android 13+ with runtime shaders supports animated skies. Earlier versions display stills.

- Start on Earth. The first visible visit after 05:00 local time advances the itinerary one stop, even if you missed several days. See all 22 before a repeat.
- Tap the counter for the atlas. Manual selections last until 05:00. You can pin a destination, unpin it or resume the route.
- Tap the sky to open the observatory. Drag to spin, tap to recenter or replay the arrival. The logbook records first visits and spontaneous sightings. Simulating a phenomenon does not earn a sighting.
- Tap the local time, temperature and date for the corresponding apps. App detection depends on the device. If no weather app is found the temperature opens settings.
- Spanish phones get Spanish text. Other languages default to English. The web demo also has a language switch, mock temperature and a Next day simulator. Progress is separate.

## Observations

Earth's light uses a solar approximation. The Moon uses a mean phase cycle. The framing compresses size differences. Spinning skies, satellites, alignments, flares, twin comets and a distant supernova are artistic simulations. Íride is fictional. The magnetar and black hole represent classes of objects. The four real exoplanets are artist impressions. [Catalogue with sources](src/catalog.json).

## Privacy

The widget stores its itinerary, optional city and journal locally. It uses the launcher's battery, saver, alarm, clock and installed apps for animation and shortcuts. Every 30 minutes it requests temperature from wttr.in by IP estimation, or sends a city if set. Choosing location sends coordinates rounded to one decimal place after permission. All weather requests expose your IP to wttr.in. The web preview uses browser local storage with no GPS access, weather requests or analytics scripts.

## Build and checks

Python 3.11+, Pillow and skia-python 144.1 compile the shared shader and bake compatibility images. The build writes a single OWL file, store translation and standalone HTML containing the compressed widget and a WebGL 2 version of the shader.

```sh
python src/build.py
java -jar /path/to/owl.jar check widgets/bauliere/orbita/widget.owl
python tests/state.py /path/to/owl.jar
node tests/web.cjs
```

Use JDK 17 and the [official OWL checker](https://github.com/SimonSchubert/omarchy-widgets/tree/main/tools). Browser tests use playwright-core with Edge by default, or set CHANNEL to an installed Chromium channel. The Java host simulates Android inputs. Check real intents, power use and driver support on a device before submitting to the store.

## Credits

Based on [Globe by @tuchnyak](https://github.com/SimonSchubert/omarchy-widgets/blob/main/widgets/tuchnyak/globe/widget.owl), including the map, solar calculations and gesture concept. Earth texture credits include Natural Earth, NASA Blue Marble and nighttime lights. Additions by Bauliere. [MIT license and notices](LICENSE). Instagram [@Bauliere_](https://www.instagram.com/Bauliere_/).
