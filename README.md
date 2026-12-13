# Alertas SMN · Gran Resistencia

App web y flyer vertical (9:16) de la Subsecretaría de Asuntos Hídricos de la Municipalidad de Resistencia, con las alertas meteorológicas oficiales del Servicio Meteorológico Nacional (SMN) para Resistencia, Barranqueras, Fontana y Puerto Vilelas (Chaco).

## Qué hace

- Muestra el nivel de alerta vigente para la zona de Resistencia y su significado (Amarillo, Naranja, Rojo).
- Dibuja un mapa del NEA con las zonas bajo alerta y la zona de Resistencia marcada.
- Muestra la barra de franjas horarias (madrugada, mañana, tarde y noche) de los próximos días, calculada con el reloj del dispositivo.
- Incluye el texto oficial de la alerta, la tabla de zonas del NEA y los avisos a corto plazo.
- Permite cargar un archivo CAP (XML) del SMN para sumar una emisión nueva al mapa y a las franjas. Se procesa en el navegador y no se envía a ningún lado.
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
| `flyer/` | Flyer de alerta 1080 x 1920 de la emisión del sábado 12/12/2026 a las 18:25 h y flyer de recomendaciones para los días de lluvia |
| `datos/` | Ítems de la emisión, polígonos de las zonas de alerta copiados del feed CAP y geometría de provincias y departamentos |
| `scripts/` | `build.py` arma `app/index.html` desde `tpl.html`; `placa_muni.py` genera el flyer de alerta y `placa_recos.py` el de recomendaciones, con Pillow |
| `assets/` | Logo de la Municipalidad, íconos de ResiBot, teléfono y WhatsApp, íconos de las recomendaciones (tomados de la placa oficial) y la tipografía Nunito |

## Regenerar

```
pip install pillow
python3 scripts/build.py
python3 scripts/placa_muni.py flyer/flyer.png
```

Para una emisión nueva hay que actualizar `datos/emision_*.py` (y los polígonos si cambian las zonas) y los textos fijos del flyer (vigencia, título y fecha de emisión).

## De dónde salen los datos

- Feed oficial CAP del SMN: https://ssl.smn.gob.ar/CAP/AR.php
- Avisos a corto plazo del SMN: https://ssl.smn.gob.ar/feeds/CAP/avisocortoplazo/rss_acpCAP.xml
- Los niveles siguen la severidad del CAP: moderada es Amarillo, severa es Naranja y extrema es Rojo.
- Las horas del CAP vienen marcadas como -03:00 pero se comportan como UTC, por eso la app resta 3 horas para mostrar la hora argentina.
- Los teléfonos de emergencia (ResiBot y Defensa Civil) y las recomendaciones salen de las placas oficiales de la Municipalidad de Resistencia.

## Límites

- La app no consulta el SMN por su cuenta: muestra una copia de la emisión del sábado 12/12/2026 a las 18:25 h. Cuando la copia tiene muchas horas o ya no cubre el momento actual, la app lo avisa.
- El flyer es una imagen fija de esa emisión. Si se carga un archivo nuevo en la app, el mapa y las franjas cambian pero el flyer no.
- La fuente oficial siempre es https://www.smn.gob.ar/alertas.

La tipografía Nunito (assets/fonts) se distribuye bajo la licencia SIL Open Font License 1.1.
