# Amanecer en el Abismo: web estática lista para publicar

Blog de Isaac Vidal Sánchez. Sustituye a la web de Squarespace en **www.amanecerenelabismo.com**: se conserva el dominio y solo cambia el hosting.

```
site/   la web ya generada: publica ESTA carpeta en la raíz del dominio
src/    lo necesario para regenerarla
```

## Publicar

`site/` es HTML estático, sin build ni servidor de aplicación: 78 páginas, cada una en `<ruta>/index.html`, más `404.html`, `sitemap.xml`, `robots.txt` y `relatos/feed.xml`.

- Hay que publicarla **en la raíz del dominio**. Todos los enlaces son absolutos (`/relatos/...`), así que no funciona en un subdirectorio, como GitHub Pages en `usuario.github.io/repo/`.
- Host canónico: `https://www.amanecerenelabismo.com`. Las URLs canónicas, el sitemap y el feed usan ese origen. Redirige el dominio sin www a la versión con www con un 301.
- Para los errores 404, sirve `404.html` con estado 404.

## Ajustes que necesitan el servidor (antes los hacía Netlify)

### 1. Redirecciones: `site/_redirects`

El archivo está en formato Netlify: `origen  destino  código`. Si el nuevo hosting no lo lee, hay que pasar estas reglas a su configuración (Apache `.htaccess`, Nginx, Cloudflare, Vercel...).

- **43 redirecciones 301**: URLs antiguas de Squarespace sin página equivalente (tags, categorías, `/home`, subrutas de arquetipos `/heroe/*`, etc.). La lista completa, con su origen, está en `src/tools/redirect-map.csv`. Las otras 76 URLs antiguas conservan exactamente la misma ruta y no necesitan regla.
- **`/libro` → Amazon con 302** (temporal a propósito). Todos los botones y banners del libro apuntan a `/libro`, así que basta con cambiar esta regla para cambiar el destino. Destino actual: https://www.amazon.es/dp/B08S47MXLJ
- **`/suscribete/*` → `/relatos/` con 301.** La newsletter se ha eliminado.
- **Falta la regla del feed antiguo:** el feed de Squarespace era `/relatos?format=rss` (con FeedBurner). Conviene redirigir esa URL **con su parámetro** a `/relatos/feed.xml` con un 301 para no perder suscriptores RSS. Netlify no permitía hacerlo de forma limpia con `_redirects`, y casi cualquier otro servidor sí.

### 2. Cabeceras: `site/netlify.toml`

Solo son de caché, y es opcional replicarlas:
- `/img/*` y `/fonts/*`: `Cache-Control: public, max-age=31536000, immutable`
- `/art/*`: 7 días. Si se cambia un SVG, cámbiale el nombre.
- `/relatos/feed.xml`: `Content-Type: application/rss+xml; charset=utf-8`

### 3. Formulario de contacto: hay que sustituirlo

`/contacto/` usa **Netlify Forms** (`data-netlify="true"`), que solo funciona en Netlify. En otro hosting el envío no llega a ningún sitio. Hay que conectarlo a otro servicio, por ejemplo un script PHP con `mail()`, Formspree, Basin o una función serverless.

- Campos: `nombre`, `apellidos`, `email`, `mensaje`. `empresa` es un honeypot antispam: descarta el envío si viene relleno.
- Tras enviar, redirige a `/contacto/gracias/`.
- Los mensajes deben llegar a **isaac@amanecerenelabismo.com**.
- Finalidad declarada en la política de privacidad: responder a la consulta y nada más. Si se añade un proveedor nuevo (Formspree u otro), hay que añadirlo en la sección 3 de `/privacidad/`.

### 4. Google Analytics y cookies

- GA4 `G-981XEWG64K`. **No se carga hasta que el visitante lo acepta** en el aviso de cookies; antes no se hace ninguna petición a Google. Señales de Google y personalización de anuncios desactivadas.
- El aviso tiene tres botones con el mismo peso: Rechazar, Configurar y Aceptar. Las categorías son: Analítica, y Podcasts y vídeos.
- 32 relatos tienen reproductor de **iVoox** y uno tiene un vídeo de **YouTube** (youtube-nocookie.com). Sus iframes tampoco se cargan sin consentimiento. Pulsar el reproductor equivale a aceptar solo esa categoría.
- La elección se guarda en `localStorage` (clave `ck`), sin cookies propias. Se puede cambiar desde cualquier botón "Configurar cookies" y desde `/privacidad/#cookies`. Al retirar el consentimiento de analítica se borran las cookies `_ga`.
- Todo está en el `<script>` final de cada página, generado desde `SCRIPT` en `build-static.py`. **No añadas el snippet estándar de GA en el `<head>`**: se saltaría el consentimiento.
- Las tipografías (Inter, Instrument Serif) están alojadas en `/fonts/`. No hay ninguna petición a terceros sin consentimiento.

### 5. Comentarios antiguos

Los 167 comentarios de la web de Squarespace (59 relatos, 4 de ellos respuestas) están incrustados como HTML estático de solo lectura al final de cada relato: nombre, fecha y texto. No hay servicio de comentarios de terceros y no se aceptan comentarios nuevos.
- Fuente: `src/tools/comments.json`, extraído de la exportación WordPress de Squarespace. Solo contiene nombre, fecha, texto y la respuesta a la que pertenece. **Nunca emails ni IPs.** La exportación original no está en el repositorio porque contiene datos personales.
- Para retirar o corregir un comentario (la política de privacidad ofrece esa opción), edita `comments.json` y regenera la web.

### 6. Menú

- "Los relatos" se abre en un contenedor gris oscuro con esquinas redondeadas. Su lista tiene scroll propio y botones por año (2018–2021) para saltar dentro de ella. La altura se ajusta a la pantalla (`fitSub` en `SCRIPT`) para que Bio, La sentencia, Contacto y el pie del menú sigan visibles.
- Pie del menú: iconos de Spotify e iVoox en el rojo de la web, que enlazan al podcast (constantes `SPOTIFY` e `IVOOX_SHOW`), y "Aviso legal" en letra pequeña gris. Los iconos son SVG en línea (`ICON_SPOTIFY`, `ICON_IVOOX`) y no cargan nada de terceros. El color rojo del icono de Spotify no sigue sus normas de marca: fue una decisión del cliente.

### 7. Aviso legal y privacidad

En `/privacidad/`, enlazado en el menú como "Aviso legal". Titular: Isaac Vidal Sánchez, blog personal sin actividad comercial, contacto isaac@amanecerenelabismo.com. Por decisión del cliente no aparecen NIF ni dirección.

## Regenerar la web

Requiere Python 3, sin dependencias.

```
python3 src/tools/build-static.py src/prototype site
```

- `src/prototype/content.json`: los 71 relatos y las páginas, exportados de Squarespace. `index.html` es el prototipo de diseño, del que se toma el CSS.
- `src/tools/`: el generador, `redirect-map.csv`, `comments.json`, las fuentes, los banners del libro y los botones del menú móvil (Figma) y la foto del libro del banner final (`libro-banner.webp`).
- En `build-static.py` se cambian el enlace de Amazon (`AMAZON`), el email (`CONTACT_EMAIL`) y el ID de GA (`GA`, dentro de `SCRIPT`).
