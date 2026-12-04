"""
Generador de las páginas de DiverGlobos.

Las cinco páginas comparten cabecera, pie de página y datos SEO, así que se
generan desde aquí para que siempre sean iguales.

Uso (desde esta carpeta):
    python3 generar_paginas.py

Cuando tengas el dominio, escríbelo en SITE_URL (sin barra final) y vuelve a
ejecutar el script: se añadirán las URL canónicas, la imagen para redes
sociales, las migas de pan para Google y se creará sitemap.xml.
"""

import json
import os

# ---------------------------------------------------------------------------
# CONFIGURACIÓN
# ---------------------------------------------------------------------------

SITE_URL = "https://diverglobos.pages.dev"  # cámbialo si usas un dominio propio
OUT = os.path.dirname(os.path.abspath(__file__))

BRAND = "DiverGlobos"
IG = "https://www.instagram.com/diverglobs/"
TAGLINE = "Decoraciones con encanto"
CITY = "Barcelona"
PRICE_FROM = "150 €"

# Preguntas frecuentes (se muestran en Inicio y Contacto y se envían a Google)
FAQS = [
    ("¿Cuánto cuesta una decoración con globos?",
     f"Mis decoraciones empiezan desde {PRICE_FROM}. El precio final depende del tamaño, "
     "la temática y los elementos que elijas, y te lo confirmo en un presupuesto antes de empezar."),
    ("¿Qué incluye el presupuesto?",
     "Todo el material necesario para tu decoración está incluido en el presupuesto que acordemos. "
     "Así sabes desde el principio cuánto vas a pagar."),
    ("¿Dónde estáis?",
     f"Estoy en {CITY}. Cuéntame dónde será tu celebración cuando me escribas y lo hablamos."),
    ("¿Cómo pido mi presupuesto?",
     "Escríbeme por Instagram a @diverglobs contándome qué quieres celebrar, la fecha, el estilo "
     "que te gusta y, si la tienes, una foto de inspiración."),
    ("¿Hacéis decoraciones temáticas?",
     "Sí. He preparado decoraciones de películas, videojuegos, fútbol o safari, entre otras. "
     "Si tienes una temática en mente, cuéntanosla."),
    ("¿Con cuánta antelación debo escribiros?",
     "Te recomiendo escribirme en cuanto tengas la fecha: así tendré más tiempo para preparar "
     "tu decoración con calma."),
]
ORG_DESC = ("Decoraciones con globos en Barcelona para cumpleaños, bodas, bautizos y baby showers. "
            "Decoraciones llenas de color, ilusión y personalidad.")

PHOTOS = [
    # archivo, texto alternativo, etiqueta, categoría, ancho, alto
    ("decoracion-globos-baby-shower", "Decoración con globos azules y plateados para baby shower, con osito y carrito", "Baby shower", "bautizos", 900, 1200),
    ("decoracion-globos-bautizo", "Decoración con globos azules, blancos y plateados para un bautizo", "Bautizo", "bautizos", 900, 1200),
    ("decoracion-globos-cumpleanos-pelicula", "Arco de globos negros, blancos y plateados para un primer cumpleaños temático de película", "Cumpleaños temático de película", "infantiles", 900, 1161),
    ("decoracion-globos-boda", "Decoración con globos blancos y dorados para una boda", "Boda", "bodas", 900, 1355),
    ("decoracion-globos-cumpleanos-encanto", "Arco de globos de colores para un cumpleaños temático de Encanto", "Cumpleaños Encanto", "infantiles", 900, 675),
    ("decoracion-globos-cumpleanos-futbol", "Decoración con globos verdes, negros y blancos para un cumpleaños de fútbol", "Cumpleaños de fútbol", "infantiles", 900, 1150),
    ("decoracion-globos-osito", "Columna de globos rosas y nude con osito de peluche", "Osito y globos", "infantiles", 900, 979),
    ("decoracion-globos-pulpo", "Decoración con globos en tonos azules y un pulpo de globos", "Pulpo de globos", "infantiles", 900, 1200),
    ("decoracion-globos-cumpleanos-roblox", "Decoración con globos de colores para un cumpleaños temático de Roblox", "Cumpleaños Roblox", "infantiles", 900, 1200),
    ("decoracion-globos-cumpleanos-safari", "Arco de globos verdes y dorados para un cumpleaños temático de safari", "Cumpleaños safari", "infantiles", 900, 1252),
]
BY = {p[0]: p for p in PHOTOS}

PAGES = [
    ("index.html", "Inicio"),
    ("creaciones.html", "Creaciones"),
    ("decoraciones.html", "Decoraciones"),
    ("sobre-mi.html", "Sobre mí"),
    ("contacto.html", "Contacto"),
]


# ---------------------------------------------------------------------------
# PIEZAS REUTILIZABLES
# ---------------------------------------------------------------------------

def url(path=""):
    if not SITE_URL:
        return ""
    # Cloudflare Pages sirve las páginas sin ".html" (creaciones.html -> /creaciones)
    return SITE_URL + "/" + ("" if path == "index.html" else path.removesuffix(".html"))


def icon(name, cls="icon"):
    return f'<svg class="{cls}" aria-hidden="true"><use href="#i-{name}"/></svg>'


def curved(uid, text):
    """Título curvo decorativo (como un sello), solo visual."""
    return (f'<svg class="curved-title" viewBox="0 0 600 130" aria-hidden="true">'
            f'<path id="{uid}" d="M50 120 Q300 6 550 120" fill="none"/>'
            f'<text text-anchor="middle"><textPath href="#{uid}" startOffset="50%">{text}</textPath></text>'
            f'</svg>')


def img(key, lazy=True, alt=None):
    p = BY[key]
    a = p[1] if alt is None else alt
    load = ' loading="lazy"' if lazy else ' fetchpriority="high"'
    return (f'<img src="images/web/{p[0]}.jpg" alt="{a}" width="{p[4]}" height="{p[5]}"'
            f'{load} decoding="async">')


def tile(key, extra=""):
    p = BY[key]
    return (f'<button type="button" class="photo-tile" data-full="images/web/{p[0]}-grande.jpg" '
            f'data-caption="{p[2]}" aria-label="Ampliar foto: {p[2]}"{extra}>'
            f'{img(key)}<span class="tile-label">{p[2]}</span></button>')


def badge(uid, text="Con encanto ✦ DiverGlobos ✦ "):
    return f'''<div class="badge" aria-hidden="true">
                        <svg viewBox="0 0 132 132">
                            <defs><path id="{uid}" d="M66 66m-46 0a46 46 0 1 1 92 0a46 46 0 1 1-92 0"/></defs>
                            <text><textPath href="#{uid}" textLength="286">{text}</textPath></text>
                        </svg>
                        <span class="badge-heart">{icon("heart")}</span>
                    </div>'''


def balloon(color, cls="", style=""):
    return f'<div class="balloon b-{color} {cls}" style="{style}"><svg><use href="#i-balloon"/></svg></div>'


def rising(specs):
    """Globos que suben desde el borde inferior de la banda al hacer scroll."""
    items = "\n                ".join(
        balloon(color, style=f"--w:{w}px; {pos}; --travel:{travel}px; --rest:{rest}px; --sway:{sway}s; --sway-d:-{i * 0.7:.1f}s")
        for i, (color, pos, w, travel, rest, sway) in enumerate(specs))
    return f'''<div class="band-clip rising" aria-hidden="true">
                {items}
            </div>'''


def marquee(words, cls=""):
    items = "".join(f'<span>{w}</span>{icon("star")}' for w in words)
    group = f'<div class="marquee-group">{items}</div>'
    return f'''<div class="marquee {cls}" aria-hidden="true">
            <div class="marquee-track">{group}{group}</div>
        </div>'''


SPRITE = '''<svg class="svg-sprite" aria-hidden="true" focusable="false">
        <symbol id="i-balloon" viewBox="0 0 60 150">
            <path class="b-string" d="M30 71c-5 14 6 26 0 40s5 25 0 39"/>
            <path class="b-body" d="M30 3C46 3 57 16 57 32 57 51 43 64 31.5 67h-3C17 64 3 51 3 32 3 16 14 3 30 3Z"/>
            <path class="b-knot" d="M26.5 66.5h7l-1.6 5h-3.8Z"/>
            <ellipse class="b-shine" cx="18" cy="22" rx="5" ry="9" transform="rotate(28 18 22)"/>
        </symbol>
        <symbol id="i-heart" viewBox="0 0 24 24">
            <path d="M12 20.5s-7.5-4.6-9.3-9.6C1.4 7.3 3.6 4 7.1 4c2.1 0 3.6 1.2 4.9 3 1.3-1.8 2.8-3 4.9-3 3.5 0 5.7 3.3 4.4 6.9-1.8 5-9.3 9.6-9.3 9.6Z" fill="currentColor"/>
        </symbol>
        <symbol id="i-arrow" viewBox="0 0 24 24">
            <path d="M5 12h14m-5-5 5 5-5 5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
        </symbol>
        <symbol id="i-external" viewBox="0 0 24 24">
            <path d="M8 16 16 8m-6.5 0H16v6.5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
        </symbol>
        <symbol id="i-chevron" viewBox="0 0 24 24">
            <path d="m9 5 7 7-7 7" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
        </symbol>
        <symbol id="i-close" viewBox="0 0 24 24">
            <path d="m6 6 12 12M18 6 6 18" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/>
        </symbol>
        <symbol id="i-instagram" viewBox="0 0 24 24">
            <rect x="3" y="3" width="18" height="18" rx="5.5" fill="none" stroke="currentColor" stroke-width="2"/>
            <circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="2"/>
            <circle cx="17.4" cy="6.6" r="1.3" fill="currentColor"/>
        </symbol>
        <symbol id="i-check" viewBox="0 0 24 24">
            <path d="m5 12.5 4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
        </symbol>
        <symbol id="i-pin" viewBox="0 0 24 24">
            <path d="M12 21.5s-7-6.4-7-12a7 7 0 0 1 14 0c0 5.6-7 12-7 12Z" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round"/>
            <circle cx="12" cy="9.5" r="2.6" fill="currentColor"/>
        </symbol>
        <symbol id="i-star" viewBox="0 0 24 24">
            <path d="M12 1.5c.9 6 3.6 8.8 10.5 10.5-6.9 1.7-9.6 4.5-10.5 10.5-.9-6-3.6-8.8-10.5-10.5C8.4 10.3 11.1 7.5 12 1.5Z" fill="currentColor"/>
        </symbol>

    </svg>'''


# ---------------------------------------------------------------------------
# SEO: <head> y datos estructurados
# ---------------------------------------------------------------------------

def structured_data(fname, title, desc, crumbs, faq=False):
    graph = []
    org = {
        "@type": "LocalBusiness",
        "name": BRAND,
        "alternateName": "Diverglobs",
        "slogan": TAGLINE,
        "description": ORG_DESC,
        "sameAs": [IG],
        "address": {"@type": "PostalAddress", "addressLocality": CITY, "addressCountry": "ES"},
        "areaServed": CITY,
        "priceRange": "Desde " + PRICE_FROM,
    }
    if SITE_URL:
        org["@id"] = url("index.html") + "#organizacion"
        org["url"] = url("index.html")
        org["logo"] = SITE_URL + "/images/web/diverglobos-logo.jpg"
        org["image"] = SITE_URL + "/images/web/diverglobos-redes.jpg"
    graph.append(org)

    site = {"@type": "WebSite", "name": BRAND, "inLanguage": "es"}
    page = {"@type": "WebPage", "name": title, "description": desc, "inLanguage": "es"}
    if SITE_URL:
        site["url"] = url("index.html")
        site["publisher"] = {"@id": org["@id"]}
        page["url"] = url(fname)
        page["isPartOf"] = {"@id": url("index.html") + "#web"}
        site["@id"] = url("index.html") + "#web"
    graph += [site, page]

    if SITE_URL and crumbs:
        graph.append({
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": name, "item": url(href)}
                for i, (href, name) in enumerate(crumbs)
            ],
        })

    if faq:
        graph.append({
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q,
                 "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in FAQS
            ],
        })

    data = {"@context": "https://schema.org", "@graph": graph}
    return json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\n    ")


def head(fname, title, desc, crumbs=None, preload_img=None, noindex=False, faq=False):
    canonical = f'\n    <link rel="canonical" href="{url(fname)}">' if SITE_URL else ""
    og_url = f'\n    <meta property="og:url" content="{url(fname)}">' if SITE_URL else ""
    og_img = (f'\n    <meta property="og:image" content="{SITE_URL}/images/web/diverglobos-redes.jpg">'
              '\n    <meta property="og:image:width" content="1200">'
              '\n    <meta property="og:image:height" content="630">'
              f'\n    <meta property="og:image:alt" content="Logo de {BRAND} junto a una decoración con globos">'
              ) if SITE_URL else ""
    robots = "noindex, follow" if noindex else "index, follow, max-image-preview:large"
    preload = (f'\n    <link rel="preload" href="images/web/{preload_img}.jpg" as="image" fetchpriority="high">'
               if preload_img else "")
    ld = "" if noindex else f'''

    <script type="application/ld+json">
    {structured_data(fname, title, desc, crumbs, faq)}
    </script>'''

    return f'''<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title>{title}</title>
    <meta name="description" content="{desc}">
    <meta name="robots" content="{robots}">{canonical}
    <meta name="theme-color" content="#3c67c6">

    <meta property="og:type" content="website">
    <meta property="og:locale" content="es_ES">
    <meta property="og:site_name" content="{BRAND}">
    <meta property="og:title" content="{title}">
    <meta property="og:description" content="{desc}">{og_url}{og_img}
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{title}">
    <meta name="twitter:description" content="{desc}">

    <link rel="icon" type="image/png" href="images/web/favicon.png">
    <link rel="apple-touch-icon" href="images/web/diverglobos-logo.jpg">

    <link rel="preload" href="fonts/fraunces.woff2" as="font" type="font/woff2" crossorigin>
    <link rel="preload" href="fonts/nunito-sans.woff2" as="font" type="font/woff2" crossorigin>{preload}
    <link rel="stylesheet" href="css/style.css">{ld}
</head>

<body>

    <a class="skip-link" href="#contenido">Saltar al contenido</a>

    {SPRITE}
'''


# ---------------------------------------------------------------------------
# CABECERA Y PIE
# ---------------------------------------------------------------------------

def header(current):
    cur = ' aria-current="page"'
    links = "\n".join(
        f'                    <a href="{href}"{cur if href == current else ""}>{name}</a>'
        for href, name in PAGES)
    return f'''

    <!-- CABECERA -->
    <header class="site-header" id="site-header">
        <div class="container">
            <div class="header-bar">

                <a href="index.html" class="logo-link" aria-label="{BRAND}, ir al inicio">
                    <img src="images/web/diverglobos-logo.jpg" alt="" class="site-logo" width="52" height="52">
                    <span class="logo-text">{BRAND}</span>
                </a>

                <nav class="main-nav" id="main-nav" aria-label="Principal">
{links}
                </nav>

                <a href="{IG}" class="button button-dark button-small header-cta" target="_blank" rel="noopener noreferrer">
                    {icon("instagram")}
                    Escríbeme
                </a>

                <button class="menu-toggle" id="menu-toggle" type="button"
                        aria-label="Abrir menú" aria-expanded="false" aria-controls="main-nav">
                    <span></span><span></span><span></span>
                </button>

            </div>
        </div>
    </header>
'''


LIGHTBOX = f'''
    <!-- VISOR DE FOTOS -->
    <dialog class="lightbox" id="lightbox" aria-label="Fotografía ampliada">
        <figure class="lightbox-figure">
            <img id="lightbox-image" src="images/web/diverglobos-logo.jpg" alt="">
            <figcaption id="lightbox-caption"></figcaption>
        </figure>
        <button class="round-button lightbox-close" id="lightbox-close" type="button" aria-label="Cerrar">{icon("close")}</button>
        <button class="round-button lightbox-prev" id="lightbox-prev" type="button" aria-label="Foto anterior">{icon("chevron", "icon flip")}</button>
        <button class="round-button lightbox-next" id="lightbox-next" type="button" aria-label="Foto siguiente">{icon("chevron")}</button>
    </dialog>
'''


def footer(current):
    def li(href, name):
        cur = ' aria-current="page"' if href == current else ""
        return f'<li><a href="{href}"{cur}>{name}</a></li>'

    pages = "\n                            ".join(li(h, n) for h, n in PAGES)
    occ = "\n                            ".join(li(h, n) for h, n in [
        ("decoraciones.html#cumpleanos", "Decoración de cumpleaños"),
        ("decoraciones.html#bodas", "Decoración de bodas"),
        ("decoraciones.html#bautizos", "Decoración de bautizos"),
        ("decoraciones.html#baby-showers", "Decoración de baby showers"),
    ])
    word = "".join(f"<span>{c}</span>" for c in BRAND)
    return f'''

    <!-- PIE DE PÁGINA -->
    <footer class="site-footer">

        <div class="footer-main band band-deep scallop-top">
            <div class="container">

                <div class="footer-top">

                    <div class="footer-brand-block">
                        <a href="index.html" class="logo-link" aria-label="{BRAND}, ir al inicio">
                            <img src="images/web/diverglobos-logo.jpg" alt="" class="site-logo" width="60" height="60" loading="lazy">
                            <span class="logo-text">{BRAND}</span>
                        </a>
                        <span class="footer-tagline">{TAGLINE}</span>
                        <p>
                            Creo decoraciones con globos llenas de color,
                            ilusión y personalidad para acompañarte en tus
                            celebraciones más especiales en {CITY}.
                        </p>
                        <a href="{IG}" class="button button-solid" target="_blank" rel="noopener noreferrer">
                            {icon("instagram")}
                            Cuéntame tu idea
                        </a>
                    </div>

                    <nav class="footer-col" aria-label="Páginas">
                        <h3>Explora</h3>
                        <ul>
                            {pages}
                        </ul>
                    </nav>

                    <nav class="footer-col" aria-label="Ocasiones">
                        <h3>Ocasiones</h3>
                        <ul>
                            {occ}
                        </ul>
                    </nav>

                    <div class="footer-col">
                        <h3>Sígueme</h3>
                        <ul>
                            <li><a href="{IG}" target="_blank" rel="noopener noreferrer">{icon("instagram")} @diverglobs</a></li>
                            <li><a href="{IG}" target="_blank" rel="noopener noreferrer">Escríbeme por Instagram {icon("external")}</a></li>
                            <li class="footer-place">{icon("pin")} {CITY}</li>
                        </ul>
                    </div>

                </div>

                <p class="footer-big" aria-hidden="true">{word}</p>

            </div>

            <div class="footer-bottom">
                <div class="container footer-bottom-inner">
                    <p>&copy; <span id="current-year">2026</span> {BRAND}. Todos los derechos reservados.</p>
                    <p>Decoraciones hechas con ilusión {icon("heart", "icon heart")}</p>
                    <button class="to-top" id="to-top" type="button">
                        Volver arriba {icon("arrow")}
                    </button>
                </div>
            </div>
        </div>

    </footer>

    <script src="js/script.js"></script>

</body>
</html>
'''


def cta(band="mustard", balloons=None):
    balloons = balloons or [
        ("blush", "left:3%", 92, 520, 40, 5.2),
        ("terracotta", "left:12%", 66, 460, 150, 4.6),
        ("cream", "left:20%", 56, 420, 20, 5.8),
        ("deep", "right:18%", 60, 440, 60, 4.9),
        ("blush", "right:9%", 80, 500, 170, 5.4),
        ("terracotta", "right:2%", 98, 540, 10, 6.0),
    ]
    return f'''
        <!-- LLAMADA FINAL -->
        <section class="cta band band-{band} wave-top" data-scroll="enter" data-pause-offscreen>
            {rising(balloons)}
            <div class="container" data-reveal>
                <span class="eyebrow">¡Vamos a crear algo bonito!</span>
                <h2>¿Tienes una idea en mente?</h2>
                <p>
                    Cuéntame qué quieres celebrar, qué estilo te gusta
                    o qué tienes en mente. Escríbeme por Instagram y
                    daré forma a una decoración especial para ti.
                </p>
                <div class="button-row">
                    <a href="{IG}" class="button button-dark" target="_blank" rel="noopener noreferrer">
                        {icon("instagram")}
                        Cuéntame tu idea por Instagram
                    </a>
                </div>
            </div>
        </section>
'''


def page_hero(crumb_name, eyebrow, title, text, photo):
    p = BY[photo]
    return f'''
        <section class="page-hero band band-deep edge-scallop" data-pause-offscreen>
            <div class="page-hero-shape" aria-hidden="true">
                <img src="images/web/{p[0]}.jpg" alt="" width="{p[4]}" height="{p[5]}" fetchpriority="high" decoding="async">
            </div>
            <div class="container">
                <nav class="breadcrumbs" aria-label="Estás aquí">
                    <ol>
                        <li><a href="index.html">Inicio</a></li>
                        <li aria-current="page">{crumb_name}</li>
                    </ol>
                </nav>
                <span class="eyebrow">{eyebrow}</span>
                <h1>{title}</h1>
                <p>{text}</p>
            </div>
        </section>
'''


def process_block(eyebrow, title, intro, steps, band="deep", wave=True):
    """Cómo funciona, presentado como una hoja de presupuesto."""
    rows = "\n".join(f'''
                            <tr>
                                <td class="doc-num">0{i + 1}</td>
                                <th scope="row">{t}</th>
                                <td>{p}</td>
                            </tr>''' for i, (t, p) in enumerate(steps))
    return f'''
        <section class="section band band-{band}{" wave-top" if wave else ""} process">
            <div class="container">

                <article class="doc" data-reveal>

                    <span class="doc-sticker" aria-hidden="true">€</span>

                    <header class="doc-head">
                        <div>
                            <span class="eyebrow">{eyebrow}</span>
                            <h2>{title}</h2>
                            <p>{intro}</p>
                        </div>
                        <dl class="doc-meta">
                            <div><dt>De</dt><dd>{BRAND}</dd></div>
                            <div><dt>Dónde</dt><dd>{CITY}</dd></div>
                            <div><dt>Contacto</dt><dd>@diverglobs</dd></div>
                        </dl>
                    </header>

                    <div class="doc-table-wrap">
                        <table class="doc-table">
                            <thead>
                                <tr><th scope="col">Nº</th><th scope="col">Paso</th><th scope="col">Qué ocurre</th></tr>
                            </thead>
                            <tbody>{rows}
                            </tbody>
                        </table>
                    </div>

                    <div class="doc-foot">
                        <div class="doc-included">
                            <p class="doc-label">Incluido en tu presupuesto</p>
                            <ul>
                                <li>{icon("check")} Todo el material necesario</li>
                                <li>{icon("check")} Decoración pensada para tu celebración</li>
                                <li>{icon("check")} Temática a tu gusto</li>
                            </ul>
                        </div>
                        <div class="doc-total">
                            <div class="doc-total-box">
                                <span>Total desde</span>
                                <strong>{PRICE_FROM}</strong>
                            </div>
                            <p class="doc-note">El precio final depende del tamaño y la temática de tu decoración.</p>
                            <a href="{IG}" class="button button-dark" target="_blank" rel="noopener noreferrer">
                                {icon("instagram")}
                                Pide tu presupuesto
                            </a>
                        </div>
                    </div>

                </article>

            </div>
        </section>
'''


def faq_block(band="cream"):
    items = "\n".join(f'''
                    <details class="faq"{" open" if i == 0 else ""}>
                        <summary>{q}<span class="faq-icon" aria-hidden="true"></span></summary>
                        <div class="faq-answer"><p>{a}</p></div>
                    </details>''' for i, (q, a) in enumerate(FAQS))
    return f'''
        <!-- PREGUNTAS FRECUENTES -->
        <section class="section band band-{band} wave-top" id="preguntas">
            <div class="container faq-layout">
                <div class="section-head left" data-reveal>
                    <span class="eyebrow">Preguntas frecuentes</span>
                    <h2>Resuelvo tus dudas</h2>
                    <p>¿No encuentras lo que buscas? Escríbeme por Instagram y te respondo encantada.</p>
                    <a href="{IG}" class="text-link" target="_blank" rel="noopener noreferrer">Escríbeme {icon("external")}</a>
                </div>
                <div class="faq-list" data-reveal>
{items}
                </div>
            </div>
        </section>
'''


# ---------------------------------------------------------------------------
# INICIO
# ---------------------------------------------------------------------------

def page_index():
    occasions = [
        ("cumpleanos", "decoracion-globos-cumpleanos-encanto", "Cumpleaños", "Dale un toque especial a ese día con una decoración llena de color y alegría."),
        ("bodas", "decoracion-globos-boda", "Bodas", "Detalles decorativos para acompañar uno de los momentos más bonitos de vuestra historia."),
        ("bautizos", "decoracion-globos-bautizo", "Bautizos", "Decoraciones dulces y delicadas para celebrar un día inolvidable en familia."),
        ("baby-showers", "decoracion-globos-osito", "Baby showers", "Una bienvenida llena de ternura, ilusión y pequeños detalles especiales."),
    ]
    occ_html = "\n".join(f'''
                    <a class="occasion" href="decoraciones.html#{oid}" data-reveal style="--delay:{i * 0.1:.1f}s">
                        <div class="occasion-photo frame">{img(key)}</div>
                        <h3 class="pill">{name}</h3>
                        <p>{text}</p>
                        <span class="more">Ver más {icon("arrow")}</span>
                    </a>''' for i, (oid, key, name, text) in enumerate(occasions))

    process = process_block(
        "Así de fácil",
        "¿Cómo pedir tu decoración con globos?",
        "Te acompaño desde la primera idea hasta el día de tu celebración.",
        [
            ("Escríbeme", "Mándame un mensaje por Instagram a @diverglobs."),
            ("Cuéntame tu idea", "Qué quieres celebrar, la fecha, qué estilo te gusta o qué tienes en mente."),
            ("Te envío tu presupuesto", "Con todo el material incluido, para que sepas desde el principio cuánto cuesta."),
            ("Doy forma a tu decoración", "Daré forma a una decoración especial para tu celebración."),
        ])

    tiles = "\n".join("                        " + tile(p[0]) for p in PHOTOS)

    return f'''
    <main id="contenido">

        <!-- PORTADA A TODO EL ANCHO -->
        <section class="hero band band-deep edge-scallop" id="inicio" data-scroll="leave" data-pause-offscreen>

            <div class="container hero-layout">

                <div class="hero-content">
                    <h1>
                        <span class="line"><span>Decoraciones</span></span>
                        <span class="line"><span>con globos</span></span>
                        <span class="line"><span class="sub">para momentos especiales</span></span>
                    </h1>

                    <p class="hero-text">
                        Creo decoraciones con globos llenas de color,
                        ilusión y personalidad para acompañarte en tus
                        celebraciones más especiales en {CITY}: cumpleaños,
                        bodas, bautizos y baby showers.
                    </p>

                    <div class="button-row">
                        <a href="creaciones.html" class="button button-solid">
                            Descubre mis creaciones
                            {icon("arrow", "icon icon-arrow")}
                        </a>
                        <a href="contacto.html" class="button">
                            Cuéntame tu idea
                        </a>
                    </div>

                    <ul class="hero-facts">
                        <li><strong>Desde {PRICE_FROM}</strong></li>
                        <li>{icon("check")} Material incluido</li>
                        <li>{icon("pin")} {CITY}</li>
                    </ul>
                </div>

                <div class="hero-visual">
                    <div class="frame hero-photo">
                        {img("decoracion-globos-cumpleanos-pelicula", lazy=False)}
                    </div>

                    <!-- Ramo de globos: suben al cargar, explotan al hacer clic y se van volando al bajar -->
                    <div class="bouquet" aria-hidden="true">
                        {balloon("blush", "b-1")}
                        {balloon("terracotta", "b-2")}
                        {balloon("mustard", "b-3")}
                        {balloon("cream", "b-4")}
                    </div>

                    {badge("badge-hero")}
                </div>

            </div>
        </section>


        <!-- OCASIONES -->
        <section class="section band band-cream" data-scroll="enter" data-pause-offscreen>
            {rising([
                ("blush", "left:2%", 80, 520, 260, 5.2),
                ("mustard", "left:7%", 58, 460, 90, 4.4),
                ("terracotta", "right:3%", 86, 560, 300, 5.9),
                ("accent", "right:9%", 54, 420, 60, 4.8),
            ])}
            <div class="container">

                <div class="section-head" data-reveal>
                    {curved("curva-ocasiones", "Para cada ocasión")}
                    <h2>Momentos que merecen celebrarse</h2>
                    <p>
                        Cuéntame qué celebras y buscaré una decoración
                        que encaje contigo.
                    </p>
                </div>

                <div class="occasion-grid">
{occ_html}
                </div>

            </div>
        </section>

        {marquee(["Pequeños detalles, grandes recuerdos", "Arcos de globos", "Cumpleaños", "Bodas", "Bautizos", "Baby showers"])}


        <!-- CARRUSEL -->
        <section class="section band band-sand">
            <div class="container">

                <div class="gallery-top">
                    <div class="section-head left" data-reveal>
                        <span class="eyebrow">Un mundo de posibilidades</span>
                        <h2>Un poquito de inspiración</h2>
                        <p>Cada celebración es diferente y cada decoración tiene su propia magia.</p>
                    </div>

                    <div class="gallery-controls">
                        <button class="round-button" id="gallery-prev" type="button" aria-label="Fotos anteriores" disabled>{icon("chevron", "icon flip")}</button>
                        <button class="round-button" id="gallery-next" type="button" aria-label="Fotos siguientes">{icon("chevron")}</button>
                    </div>
                </div>

                <div class="gallery-viewport" id="gallery-viewport" tabindex="0" role="region"
                     aria-label="Galería de decoraciones con globos. Usa las flechas del teclado para navegar.">
                    <div class="gallery-track" id="gallery-track">
{tiles}
                    </div>
                </div>

                <div class="gallery-dots" id="gallery-dots" aria-label="Posición de la galería"></div>

                <p style="text-align:center; margin: 34px 0 0">
                    <a href="creaciones.html" class="text-link">Ver todas mis creaciones {icon("arrow")}</a>
                </p>

            </div>
        </section>


        <!-- CÓMO FUNCIONA -->
{process}

        <!-- SOBRE MÍ -->
        <section class="section band band-cream wave-top">
            <div class="container split">

                <div class="split-media" data-reveal data-pause-offscreen>
                    <div class="frame">{img("decoracion-globos-pulpo")}</div>
                    {badge("badge-about", "Hecho con ilusión ✦ DiverGlobos ✦ ")}
                </div>

                <div class="split-text" data-reveal>
                    <span class="eyebrow">La ilusión está en los detalles</span>
                    <h2>Detrás de cada decoración hay una ilusión</h2>
                    <p>
                        En {BRAND} creo que los momentos especiales
                        merecen detalles que los hagan todavía más bonitos.
                    </p>
                    <p class="quote">Tú imaginas el momento. ¡Yo pongo la magia!</p>
                    <a href="sobre-mi.html" class="text-link">Conóceme {icon("arrow")}</a>
                </div>

            </div>
        </section>

{faq_block("sand")}
{cta()}
    </main>
{LIGHTBOX}'''


# ---------------------------------------------------------------------------
# CREACIONES
# ---------------------------------------------------------------------------

def page_creaciones():
    tiles = "\n".join("                    " + tile(p[0], f' data-category="{p[3]}"') for p in PHOTOS)
    hero = page_hero(
        "Creaciones",
        "Un mundo de posibilidades",
        "Mis decoraciones con globos",
        "Cada celebración es diferente y cada decoración tiene su propia magia. Toca cualquier foto para verla en grande.",
        "decoracion-globos-cumpleanos-safari")
    return f'''
    <main id="contenido">
{hero}
        <section class="section band band-cream">
            <div class="container">

                <h2 class="sr-only">Galería de decoraciones</h2>

                <div class="filters" role="group" aria-label="Filtrar decoraciones por ocasión">
                    <button class="filter" type="button" data-filter="todas" aria-pressed="true">Todas</button>
                    <button class="filter" type="button" data-filter="infantiles" aria-pressed="false">Cumpleaños infantiles</button>
                    <button class="filter" type="button" data-filter="bautizos" aria-pressed="false">Bautizos y baby showers</button>
                    <button class="filter" type="button" data-filter="bodas" aria-pressed="false">Bodas</button>
                </div>
                <p class="sr-only" id="filter-status" aria-live="polite"></p>

                <div class="photo-grid" id="photo-grid" data-gallery="grid">
{tiles}
                </div>

            </div>
        </section>

{cta("blush", [
        ("cream", "left:3%", 92, 520, 40, 5.2),
        ("terracotta", "left:13%", 64, 460, 150, 4.6),
        ("mustard", "right:14%", 62, 440, 60, 4.9),
        ("deep", "right:3%", 94, 540, 10, 6.0),
    ])}
    </main>
{LIGHTBOX}'''


# ---------------------------------------------------------------------------
# DECORACIONES
# ---------------------------------------------------------------------------

def page_decoraciones():
    rows = [
        ("cumpleanos", "decoracion-globos-cumpleanos-roblox", "blush", "mustard", "Color y alegría", "Decoración de cumpleaños",
         "Dale un toque especial a ese día con una decoración llena de color y alegría.",
         "Temáticas de películas, videojuegos, deportes o animales: busco la que más ilusión le haga a quien cumple años."),
        ("bodas", "decoracion-globos-boda", "mustard", "blush", "Vuestra historia", "Decoración de bodas",
         "Detalles decorativos para acompañar uno de los momentos más bonitos de vuestra historia.", ""),
        ("bautizos", "decoracion-globos-bautizo", "accent", "terracotta", "En familia", "Decoración de bautizos",
         "Decoraciones dulces y delicadas para celebrar un día inolvidable en familia.", ""),
        ("baby-showers", "decoracion-globos-osito", "blush-light", "accent", "Una gran bienvenida", "Decoración de baby showers",
         "Una bienvenida llena de ternura, ilusión y pequeños detalles especiales.", ""),
    ]
    html_rows = []
    for i, (rid, key, color, shape, tag, title, text, extra) in enumerate(rows):
        rev = " reverse" if i % 2 else ""
        extra_p = f"<p>{extra}</p>" if extra else ""
        html_rows.append(f'''
                <article class="split occasion-row{rev}" id="{rid}" style="--row-color: var(--{color}); --shape: var(--{shape})">
                    <div class="split-media" data-reveal>
                        <div class="frame">{img(key)}</div>
                    </div>
                    <div class="split-text" data-reveal>
                        <span class="tag">{tag}</span>
                        <h2>{title}</h2>
                        <p>{text}</p>
                        {extra_p}
                        <a href="contacto.html" class="text-link">Cuéntame tu idea {icon("arrow")}</a>
                    </div>
                </article>''')

    themes = ["decoracion-globos-cumpleanos-encanto", "decoracion-globos-cumpleanos-futbol",
              "decoracion-globos-cumpleanos-safari", "decoracion-globos-pulpo",
              "decoracion-globos-cumpleanos-pelicula", "decoracion-globos-osito"]
    theme_tiles = "\n".join("                    " + tile(k) for k in themes)

    hero = page_hero(
        "Decoraciones",
        "Para cada ocasión",
        "Decoraciones con globos para cada ocasión",
        f"Cumpleaños, bodas, bautizos y baby showers en {CITY}. Decoraciones desde {PRICE_FROM}, con todo el material incluido en el presupuesto.",
        "decoracion-globos-boda")

    return f'''
    <main id="contenido">
{hero}
        <section class="section band band-cream">
            <div class="container occasion-rows">
{"".join(html_rows)}
            </div>
        </section>

        <section class="section band band-sand wave-top" data-scroll="enter" data-pause-offscreen>
            {rising([
                ("blush", "left:2%", 76, 520, 200, 5.3),
                ("terracotta", "right:3%", 84, 540, 260, 5.8),
            ])}
            <div class="container">
                <div class="section-head" data-reveal>
                    {curved("curva-tematicas", "Tú eliges la temática")}
                    <h2>¿Tienes otra celebración en mente?</h2>
                    <p>Estas son algunas de las temáticas que ya he hecho realidad.</p>
                </div>
                <div class="theme-grid" data-gallery="grid">
{theme_tiles}
                </div>
            </div>
        </section>

{cta()}
    </main>
{LIGHTBOX}'''


# ---------------------------------------------------------------------------
# SOBRE MÍ
# ---------------------------------------------------------------------------

def page_sobre_mi():
    hero = page_hero(
        "Sobre mí",
        "La ilusión está en los detalles",
        "Detrás de cada decoración hay una ilusión",
        "Pequeños detalles, grandes recuerdos.",
        "decoracion-globos-pulpo")

    return f'''
    <main id="contenido">
{hero}
        <section class="section band band-cream">
            <div class="container split">

                <div class="split-media" data-reveal data-pause-offscreen style="--shape: var(--blush)">
                    <div class="frame">{img("decoracion-globos-osito")}</div>
                    {badge("badge-about", "Hecho con ilusión ✦ DiverGlobos ✦ ")}
                </div>

                <div class="split-text" data-reveal>
                    <span class="eyebrow">Mi esencia</span>
                    <h2>Momentos especiales, detalles todavía más bonitos</h2>
                    <p>
                        En {BRAND} creo que los momentos especiales
                        merecen detalles que los hagan todavía más bonitos.
                    </p>
                    <p>
                        Cada idea es una oportunidad para crear algo único.
                        Me encanta dar forma a tus propuestas y preparar
                        decoraciones con globos que acompañen tus recuerdos
                        más felices.
                    </p>
                    <p class="quote">Tú imaginas el momento. ¡Yo pongo la magia!</p>
                </div>

            </div>
        </section>

        <section class="section band band-sand wave-top" data-scroll="enter" data-pause-offscreen>
            {rising([
                ("blush", "left:2%", 80, 520, 220, 5.1),
                ("mustard", "right:3%", 72, 500, 160, 5.7),
            ])}
            <div class="container">
                <div class="section-head" data-reveal>
                    <span class="eyebrow">Hecho con ilusión</span>
                    <h2>Un poquito de {BRAND}</h2>
                </div>
                <div class="theme-grid" data-gallery="grid">
                    {tile("decoracion-globos-pulpo")}
                    {tile("decoracion-globos-cumpleanos-roblox")}
                    {tile("decoracion-globos-baby-shower")}
                </div>
                <p style="text-align:center; margin: 38px 0 0">
                    <a href="creaciones.html" class="text-link">Ver todas mis creaciones {icon("arrow")}</a>
                </p>
            </div>
        </section>

{cta()}
    </main>
{LIGHTBOX}'''


# ---------------------------------------------------------------------------
# CONTACTO
# ---------------------------------------------------------------------------

def page_contacto():
    process = process_block(
        "Para empezar",
        "¿Qué nos cuentas?",
        "Con estas tres cosas ya puedo empezar a imaginar tu decoración y prepararte el presupuesto.",
        [
            ("Qué quieres celebrar", "Un cumpleaños, una boda, un bautizo, un baby shower… o cualquier otra celebración."),
            ("Cuándo y dónde", f"La fecha y el lugar de tu celebración. Estoy en {CITY}."),
            ("Qué estilo te gusta", "Colores, temática o una foto de inspiración: cualquier detalle me ayuda."),
        ], band="sand")

    feed_keys = ["decoracion-globos-boda", "decoracion-globos-baby-shower",
                 "decoracion-globos-cumpleanos-encanto", "decoracion-globos-cumpleanos-safari"]
    feed = "\n".join(f'''
                    <a href="{IG}" target="_blank" rel="noopener noreferrer" data-reveal style="--delay:{i * 0.08:.2f}s" aria-label="Ver en Instagram: {BY[k][2]}">
                        {img(k)}
                        <span class="overlay" aria-hidden="true">{icon("instagram")} Ver en Instagram</span>
                    </a>''' for i, k in enumerate(feed_keys))

    hero = page_hero(
        "Contacto",
        "¡Vamos a crear algo bonito!",
        "Pide tu decoración con globos",
        "¿Tienes una idea en mente? Escríbeme por Instagram y daré forma a una decoración especial para ti.",
        "decoracion-globos-cumpleanos-encanto")

    return f'''
    <main id="contenido">
{hero}
        <section class="section band band-cream">
            <div class="container">

                <div class="contact-card" data-reveal>
                    <div class="contact-card-text">
                        <span class="eyebrow">Hablamos por Instagram</span>
                        <h2>Cuéntame tu idea</h2>
                        <p>
                            Cuéntame qué quieres celebrar, qué estilo te gusta
                            o qué tienes en mente. Escríbeme por Instagram y
                            daré forma a una decoración especial para ti.
                        </p>
                        <a href="{IG}" class="button button-dark" target="_blank" rel="noopener noreferrer">
                            {icon("instagram")}
                            Escríbeme por Instagram
                        </a>
                    </div>
                    <div class="contact-card-side">
                        <div>
                            <div class="ig-big" aria-hidden="true">{icon("instagram")}</div>
                            <a class="handle" href="{IG}" target="_blank" rel="noopener noreferrer">@diverglobs</a>
                        </div>
                    </div>
                </div>

            </div>
        </section>

{process}
        <section class="section band band-cream wave-top">
            <div class="container">
                <div class="gallery-top">
                    <div class="section-head left" data-reveal>
                        <span class="eyebrow">Sígueme e inspírate</span>
                        <h2>Un poquito de {BRAND}</h2>
                    </div>
                    <a href="{IG}" class="text-link" target="_blank" rel="noopener noreferrer">@diverglobs {icon("external")}</a>
                </div>
                <div class="insta-feed">
{feed}
                </div>
            </div>
        </section>
{faq_block("sand")}
    </main>
'''


# ---------------------------------------------------------------------------
# 404
# ---------------------------------------------------------------------------

def page_404():
    return f'''
    <main id="contenido">
        <section class="not-found band band-deep" data-scroll="enter">
            {rising([
                ("blush", "left:6%", 86, 400, 60, 5.2),
                ("mustard", "left:16%", 60, 360, 160, 4.8),
                ("terracotta", "right:14%", 66, 380, 120, 5.5),
                ("blush", "right:5%", 92, 420, 40, 6.0),
            ])}
            <div class="container">
                <span class="eyebrow">¡Ups! Este globo se ha escapado</span>
                <h1>404</h1>
                <p>La página que buscas no existe o ha cambiado de sitio.</p>
                <div class="button-row">
                    <a href="index.html" class="button button-solid">Volver al inicio {icon("arrow", "icon icon-arrow")}</a>
                    <a href="creaciones.html" class="button">Ver creaciones</a>
                </div>
            </div>
        </section>
    </main>
'''


# ---------------------------------------------------------------------------
# GENERAR
# ---------------------------------------------------------------------------

HOME = ("index.html", "Inicio")

META = {
    "index.html": (
        "Decoraciones con globos en Barcelona | DiverGlobos",
        "Decoraciones con globos en Barcelona para cumpleaños, bodas, bautizos y baby showers. Desde 150 €, con todo el material incluido. Pide tu presupuesto.",
        page_index, [HOME], "decoracion-globos-cumpleanos-pelicula"),
    "creaciones.html": (
        "Galería de decoraciones con globos | DiverGlobos",
        "Inspírate con mis decoraciones con globos en Barcelona: cumpleaños infantiles temáticos, bodas, bautizos y baby showers.",
        page_creaciones, [HOME, ("creaciones.html", "Creaciones")], None),
    "decoraciones.html": (
        "Decoración con globos para cumpleaños, bodas y bautizos | DiverGlobos",
        "Decoración con globos en Barcelona para cumpleaños, bodas, bautizos y baby showers. Temáticas a tu gusto, desde 150 € con el material incluido.",
        page_decoraciones, [HOME, ("decoraciones.html", "Decoraciones")], None),
    "sobre-mi.html": (
        "Sobre mí: decoraciones con globos hechas con ilusión | DiverGlobos",
        "Detrás de cada decoración hay una ilusión. Conoce DiverGlobos y mi forma de crear decoraciones con globos.",
        page_sobre_mi, [HOME, ("sobre-mi.html", "Sobre mí")], None),
    "contacto.html": (
        "Contacto: pide tu decoración con globos | DiverGlobos",
        "Pide presupuesto para tu decoración con globos en Barcelona: escríbeme por Instagram (@diverglobs). Desde 150 €, todo el material incluido.",
        page_contacto, [HOME, ("contacto.html", "Contacto")], None),
}

for fname, (title, desc, fn, crumbs, lcp) in META.items():
    faq = fname in ("index.html", "contacto.html")
    html = head(fname, title, desc, crumbs, lcp, faq=faq) + header(fname) + fn() + footer(fname)
    with open(os.path.join(OUT, fname), "w", encoding="utf-8") as f:
        f.write(html)
    print("ok", fname)

with open(os.path.join(OUT, "404.html"), "w", encoding="utf-8") as f:
    f.write(head("404.html", "Página no encontrada | DiverGlobos",
                 "La página que buscas no existe.", noindex=True)
            + header("") + page_404() + footer(""))
print("ok 404.html")

robots = "User-agent: *\nAllow: /\n"
if SITE_URL:
    robots += f"\nSitemap: {SITE_URL}/sitemap.xml\n"
with open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8") as f:
    f.write(robots)
print("ok robots.txt")

sitemap_path = os.path.join(OUT, "sitemap.xml")
if SITE_URL:
    entries = "\n".join(
        f"  <url><loc>{url(f)}</loc><changefreq>monthly</changefreq><priority>{'1.0' if f == 'index.html' else '0.8'}</priority></url>"
        for f, _ in PAGES)
    with open(sitemap_path, "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                f"{entries}\n</urlset>\n")
    print("ok sitemap.xml")
elif os.path.exists(sitemap_path):
    os.remove(sitemap_path)
else:
    print("(sin dominio: sitemap.xml no generado)")
