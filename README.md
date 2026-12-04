# DiverGlobos

Web de DiverGlobos hecha con HTML, CSS y JavaScript (sin dependencias).

## Páginas

- `index.html` — Inicio: portada a todo el ancho con globos, ocasiones, carrusel,
  "¿Cómo pedir tu decoración?", esencia y llamada a Instagram.
- `creaciones.html` — Galería completa con filtros por ocasión y visor ampliado.
- `decoraciones.html` — Cumpleaños, bodas, bautizos y baby showers, más temáticas.
- `sobre-mi.html` — Sobre mí (sin datos personales, de momento).
- `contacto.html` — Cómo escribirme por Instagram.
- `404.html` — Página de "no encontrada" (Cloudflare Pages la usa automáticamente).

## Importante: las páginas se generan

Las páginas HTML, `robots.txt` y `sitemap.xml` las crea el script
`generar_paginas.py` (en esta misma carpeta). Cabecera, pie, textos y datos SEO
están ahí: **cambia el script, no el HTML**, y vuelve a ejecutarlo.
Arriba del script están la ciudad (`CITY`), el precio mínimo (`PRICE_FROM`) y las
preguntas frecuentes (`FAQS`):

    python3 generar_paginas.py

## SEO

- Cada página tiene su título, descripción, Open Graph y datos estructurados (JSON-LD).
- `SITE_URL` (en `generar_paginas.py`) es ahora `https://diverglobos.pages.dev`.
  Si conectas un dominio propio, cámbialo ahí (sin barra final) y vuelve a publicar:
  así se actualizan las URL canónicas, la imagen para redes y `sitemap.xml`.
- Las fotos tienen nombres y textos alternativos descriptivos (`decoracion-globos-…`).

## Carpetas

- `css/style.css` — todos los estilos. Colores (azul cobalto `--deep`, crema, terracota,
  mostaza, rosa y amarillo `--accent`) y fuentes en `:root`, arriba del todo.
  Para cambiar el color principal basta con tocar `--deep`, `--deep-2` y `--on-deep`.
- `js/script.js` — menú, globos, carrusel, filtros, visor y animaciones.
- `fonts/` — Fraunces (títulos) y Nunito Sans (texto).
  Incluidas, no dependen de Google.
- `images/` — fotos originales.
- `images/web/` — fotos para la web: `decoracion-globos-NOMBRE.jpg` (900 px de ancho)
  y `decoracion-globos-NOMBRE-grande.jpg` (1600 px, para el visor). Si añades una foto,
  crea las dos copias y añádela a la lista `PHOTOS` del script.

## Animaciones

- Los globos de la portada salen volando al bajar; en otras secciones van subiendo
  a medida que haces scroll. Al hacer clic explotan y se vuelven a inflar.
- Las fotos se amplían con transición; los filtros recolocan las fotos animadas.
- Entre páginas hay un fundido suave (en navegadores compatibles).
- Si el sistema tiene activado "reducir movimiento", se quitan los desplazamientos.

## Publicar

La web está en Cloudflare Pages (proyecto `diverglobos`):
https://diverglobos.pages.dev

Para publicar cambios (regenera las páginas y las sube):

    ./publicar.sh

Solo sube lo que la web necesita (sin este README ni las fotos originales).

## Probarla en local

Para ver todas las animaciones abre la web con un servidor local:

    python3 -m http.server 8765

y entra en http://localhost:8765
