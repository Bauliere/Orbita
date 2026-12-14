# Órbita

[Probar la demo](https://bauliere.github.io/Orbita/?lang=es) · [English](README.md) · [Descargar Orbita.owl](https://github.com/Bauliere/Orbita/releases/download/v0.7.0/Orbita.owl)

Un observatorio en pixel art de 3×3 para OmaLauncher, con 25 destinos, 12 fondos y 17 fenómenos. Versión preliminar 0.7.0 de [Bauliere](https://github.com/Bauliere).

![Las tres nebulosas, el agujero negro, el magnetar y cuatro exoplanetas en la demo](docs/atlas.png)

## Probar en Android

Abre la demo en un teléfono con OmaLauncher instalado, pulsa **Abrir en OmaLauncher** y revisa la importación. Si el navegador bloquea enlaces largos, descarga el archivo y cópialo como `~/.config/omalauncher/widgets/orbita.owl` en el entorno Linux del launcher. Necesitas OWL 24. Las animaciones requieren Android 13 o superior con soporte de shaders. Las versiones anteriores muestran imágenes fijas.

- Empiezas en la Tierra. En la primera visita después de las 05:00 locales avanzas un destino, aunque hayan pasado varios días. Cada vuelta recorre los 25 destinos sin repetir, incluidas la nebulosa del Anillo, los Pilares de la Creación y la nebulosa del Cangrejo.
- Toca el contador para abrir el atlas. Puedes elegir un destino por el resto del día, fijarlo o retomar el itinerario.
- Toca el cielo para abrir el observatorio. Arrastra para girar, toca para centrar y usa **Llegada** para repetir la presentación. La bitácora recuerda primeras visitas y fenómenos espontáneos. Las simulaciones manuales quedan fuera del registro.
- La franja inferior abre reloj, clima y calendario según las apps instaladas. Si falta la app de clima, la temperatura abre los ajustes del widget. Puedes elegir una ciudad, activar ubicación aproximada con marcador en la Tierra o reducir el movimiento.
- El widget usa español si el teléfono está en español e inglés en los demás casos. La web también permite cambiar de idioma y adelantar el día para explorar. Su temperatura y accesos son de muestra.

## Elegir un fondo

Toca el contador y abre **Atlas → Fondos**. Cada destino recuerda su propio fondo. Elige entre Sistema solar, Vía Láctea, Orión, Hélice, Laguna, Galaxia espiral, Cúmulo estelar, Espacio profundo, Velo violeta, Polvo de cobre, Galaxia del Sombrero y Burbuja esmeralda.

Con un toque en **Mezclar ambos** obtienes una combinación sorpresa de destino y fondo. Se activa **Fondo aleatorio**, que elige otro cielo al cambiar de día o de destino. Se conservan tus fondos guardados y la ruta diaria. Para desactivar el modo aleatorio, elige un fondo concreto o toca **Original** para recuperar el fondo inicial de ese destino.

## Observaciones

Los avistamientos espontáneos y las simulaciones manuales siguen la [lista de fenómenos de cada destino](src/phenomena.json). Busca tormentas de arena en Marte, brotes de acreción en el agujero negro y ecos de luz en las nebulosas. Cambiar el fondo conserva los fenómenos disponibles.

La iluminación terrestre y la fase lunar son aproximaciones según la fecha. El encuadre comprime las escalas. Los cielos son ilustraciones sin precisión cartográfica. Los fenómenos y las superficies de los exoplanetas son interpretaciones artísticas. El magnetar y el agujero negro representan tipos de objetos. [Catálogo con referencias](src/catalog.json).

## Privacidad y créditos

El widget conserva la ruta, la ciudad opcional y el diario localmente. Usa batería, ahorro de energía, alarma, reloj y apps instaladas para adaptar las animaciones y los accesos. Cada 30 minutos consulta la temperatura en wttr.in por IP de forma predeterminada. Si eliges ciudad envía el nombre. Si usas ubicación envía las coordenadas redondeadas a un decimal con permiso. El proveedor recibe la IP en las solicitudes. La web guarda el progreso en el navegador por separado, sin pedir ubicación ni consultar el clima.

Basado en [Globe de @tuchnyak](https://github.com/SimonSchubert/omarchy-widgets/blob/main/widgets/tuchnyak/globe/widget.owl). Conserva el mapa terrestre de Natural Earth y NASA Blue Marble con luces nocturnas, el cálculo solar y el concepto de los gestos. Ampliaciones de [Bauliere](https://github.com/Bauliere) · Instagram [@Bauliere_](https://www.instagram.com/Bauliere_/).

[Licencia MIT](LICENSE) · [Compilación y pruebas](README.md#build-and-checks)
