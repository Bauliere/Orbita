# Órbita

[Probar la demo](https://bauliere.github.io/Orbita/?lang=es) · [English](README.md) · [Descargar Orbita.owl](https://github.com/Bauliere/Orbita/releases/download/v0.8.0/Orbita.owl)

Un observatorio de 3×3 en pixel art para OmaLauncher. Elige entre 29 astros, 13 fondos y 18 fenómenos. Versión 0.8.0 de [Bauliere](https://github.com/Bauliere).

![La Tierra, Saturno, Kepler-186 f, Kepler-16b, TOI-700 d y los Pilares de la Creación](docs/atlas.png)

## Probar en Android

Abre la demo en un teléfono con OmaLauncher instalado, pulsa **Abrir en OmaLauncher** y revisa la importación. Si el navegador bloquea enlaces largos, descarga el archivo y cópialo como `~/.config/omalauncher/widgets/orbita.owl` en el entorno Linux del launcher. Necesitas OWL 24. Las animaciones requieren Android 13 o superior con soporte de shaders. Las versiones anteriores muestran imágenes fijas.

- Arrastra el astro directamente en el widget. Al detener el dedo, el ángulo se mantiene. Un toque centra la vista y vuelve a mostrar el nombre.
- Toca el contador para abrir **Astros**, elige uno y vuelve al inicio. Se conserva tu selección. En **Fondos** puedes elegir un cielo para cada astro o activar un fondo aleatorio que cambia al elegir otro astro y a las 05:00.
- Toca la hora, el clima o la fecha para abrir sus aplicaciones. Si falta la del clima, se abrirán los ajustes.
- En la demo web, el botón **Siguiente** recorre los astros. El clima de la demo es de ejemplo. La interfaz usa español en dispositivos en español e inglés en los demás.

## Qué buscar

Elige **Kepler-16b** o **Sirio A** para ver la **sizigia estelar**. Puedes reproducirla en **Fenómenos** en la web y desde **Ajustes** en el widget. El fondo **Constelaciones** dibuja Casiopea, Orión y el Carro de la Osa Mayor. Los [fenómenos](src/phenomena.json) dependen del astro elegido.

Hay cuatro exoplanetas nuevos. Busca los tonos cobrizos de TRAPPIST-1 e, las costas turquesas de Kepler-186 f, las bandas de fuego de WASP-76 b y las nubes de TOI-700 d. Son interpretaciones artísticas. Las órbitas usan los datos del [catálogo con fuentes](src/catalog.json). Los tamaños están comprimidos y los cielos son decorativos.

## Privacidad y créditos

El widget conserva la selección de astro, los fondos y la ciudad opcional localmente. Usa batería, ahorro de energía, alarma, reloj y apps instaladas para adaptar las animaciones y los accesos. Cada 30 minutos consulta la temperatura en wttr.in por IP de forma predeterminada. Si eliges ciudad envía el nombre. Si usas ubicación envía las coordenadas redondeadas a un decimal con permiso. El proveedor recibe la IP en las solicitudes. La web guarda el progreso en el navegador por separado, sin pedir ubicación ni consultar el clima.

Basado en [Globe de @tuchnyak](https://github.com/SimonSchubert/omarchy-widgets/blob/main/widgets/tuchnyak/globe/widget.owl). Conserva el mapa terrestre de Natural Earth y NASA Blue Marble con luces nocturnas, el cálculo solar y el concepto de los gestos. Ampliaciones de [Bauliere](https://github.com/Bauliere) · Instagram [@Bauliere_](https://www.instagram.com/Bauliere_/).

[Licencia MIT](LICENSE) · [Compilación y pruebas](README.md#build-and-checks)
