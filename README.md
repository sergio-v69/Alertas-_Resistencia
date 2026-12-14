# Alertas SMN · Gran Resistencia

App web y flyer vertical (9:16) de la Subsecretaría de Asuntos Hídricos de la Municipalidad de Resistencia, con las alertas meteorológicas oficiales del Servicio Meteorológico Nacional (SMN) para Resistencia, Barranqueras, Fontana y Puerto Vilelas (Chaco).

## Qué hace

- Muestra el nivel de alerta vigente para la zona de Resistencia y su significado (Amarillo, Naranja, Rojo).
- Dibuja un mapa del NEA con las zonas bajo alerta y la zona de Resistencia marcada.
- Muestra la barra de franjas horarias (madrugada, mañana, tarde y noche) de los próximos días, calculada con el reloj del dispositivo.
- Incluye el texto oficial de la alerta, la tabla de zonas del NEA y los avisos a corto plazo.
- La copia de administración (`app/index.html`, la que se abre en Claude) permite cargar un archivo CAP (XML) del SMN para sumar una emisión nueva al mapa y a las franjas. Se procesa en el navegador y no se envía a ningún lado. Esa sección no se publica en GitHub Pages: `scripts/build.py` quita todo lo marcado entre `<!--ADMIN-->` y `<!--/ADMIN-->` al armar `docs/`.
- Tiene botones para compartir el flyer de alerta, el flyer de recomendaciones para los días de lluvia, o los dos juntos (menú de compartir del teléfono, con descarga de respaldo).

## Instalar en el teléfono

La app está publicada con GitHub Pages en https://sergio-v69.github.io/Alertas-_Resistencia/ y se puede instalar sin cuenta.

- **Android (Chrome):** abrir la dirección, tocar el menú de los tres puntos y elegir "Instalar app" o "Agregar a la pantalla principal".
- **iPhone (Safari):** abrir la dirección, tocar el botón Compartir y elegir "Agregar a inicio".

Los datos de alerta son los de la última emisión cargada en el repositorio, no se actualizan solos. Para publicar una emisión nueva hay que regenerar la app y el flyer y subir los cambios.

## Estructura

| Carpeta | Contenido |
|---|---|
| `docs/` | Versión instalable que publica GitHub Pages: `index.html`, `placa.png`, `manifest.webmanifest`, `sw.js` (uso sin conexión) e íconos. La arma `build.py` |
| `app/` | `index.html` (la app completa, en un solo archivo) y `placa.png` (el flyer que usa el botón de compartir) |
| `flyer/` | `flyer_alerta_vigente.png` (flyer de alerta de la última emisión, lo reemplaza la actualización automática) y flyer de recomendaciones para los días de lluvia |
| `datos/` | `emision.json` (la última emisión leída del feed oficial: zonas, tramos, niveles y texto del SMN) y geometría de provincias y departamentos |
| `scripts/` | `smn_feed.py` lee el feed del SMN y escribe `datos/emision.json`; `build.py` arma `app/index.html` y `docs/` desde `tpl.html`; `placa_muni.py` genera el flyer de alerta y `placa_recos.py` el de recomendaciones, con Pillow; `pie_muni.py` dibuja el pie de los dos, con el logo de la Municipalidad |
| `assets/` | Logo de la Municipalidad, íconos de ResiBot, teléfono y WhatsApp, íconos de las recomendaciones (tomados de la placa oficial) y la tipografía Nunito |

## Actualización automática

La tarea `.github/workflows/actualizar-smn.yml` corre todos los días a las 6:47, 7:17, 7:47, 8:47 y 9:47 h y a las 18:47, 19:17, 19:47, 20:47 y 21:47 h (hora argentina), después de las emisiones ordinarias del SMN, que a veces salen más tarde de lo habitual. GitHub no garantiza el minuto exacto y puede saltear alguna corrida, por eso hay varias. Lee el feed oficial, y si hay una emisión nueva rehace `datos/emision.json`, la app y el flyer de alerta y los publica en GitHub Pages.

- Si el feed no se puede leer, la tarea falla y no publica nada: queda la última emisión válida con su hora.
- Si la emisión es la misma que ya está publicada, no cambia nada.
- Para correrla a mano (por ejemplo, ante una emisión extraordinaria): pestaña **Actions**, **Actualizar alertas del SMN**, **Run workflow**. La casilla "Rehacer..." fuerza a regenerar aunque la emisión no haya cambiado.

## Regenerar a mano

```
pip install pillow
python3 scripts/smn_feed.py        # lee el SMN y actualiza datos/emision.json
python3 scripts/placa_muni.py app/placa.png
python3 scripts/build.py
```

## De dónde salen los datos

- Feed oficial CAP del SMN: https://ssl.smn.gob.ar/CAP/AR.php
- Avisos a corto plazo del SMN: https://ssl.smn.gob.ar/feeds/CAP/avisocortoplazo/rss_acpCAP.xml
- Los niveles siguen la severidad del CAP: moderada es Amarillo, severa es Naranja y extrema es Rojo.
- Las horas del CAP vienen marcadas como -03:00 pero se comportan como UTC, por eso la app resta 3 horas para mostrar la hora argentina.
- Los teléfonos de emergencia (ResiBot y Defensa Civil) y las recomendaciones salen de las placas oficiales de la Municipalidad de Resistencia.

## Límites

- El navegador no consulta el SMN: la app muestra la última emisión que publicó la tarea automática. El botón Actualizar revisa si hay una publicación más nueva y recarga. Cuando la copia tiene muchas horas o ya no cubre el momento actual, la app lo avisa.
- Si se carga un archivo a mano en la app, el mapa y las franjas cambian pero el flyer no.
- La fuente oficial siempre es https://www.smn.gob.ar/alertas.

La tipografía Nunito (assets/fonts) se distribuye bajo la licencia SIL Open Font License 1.1.

## Mapa

El mapa interactivo usa [Leaflet](https://leafletjs.com) 1.9.4 (código abierto, licencia BSD-2-Clause) y las calles de [OpenStreetMap](https://www.openstreetmap.org/copyright) (© colaboradores de OpenStreetMap, licencia ODbL). Las zonas y niveles son los del SMN. Si las calles no cargan, el mapa se dibuja con los límites de provincias y departamentos; si Leaflet no carga, queda el mapa dibujado anterior.

## Derechos

© 2026 Sergio Vich. Todos los derechos reservados. Los derechos intelectuales sobre el desarrollo, la programación, el diseño de la aplicación y de sus flyers, los textos propios y todo otro contenido original que no tenga derechos registrados a favor de terceros pertenecen a Sergio Vich. Los datos y avisos de alerta son del Servicio Meteorológico Nacional, y los nombres, logos y marcas de la Municipalidad de Resistencia, del SMN y de otras instituciones pertenecen a sus respectivos titulares.
