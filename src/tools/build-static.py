#!/usr/bin/env python3
"""Pre-render the Amanecer en el abismo prototype into a static, crawlable site for Netlify.

Usage: python3 -I build-static.py <prototype_dir> <out_dir>

Every URL the old Squarespace site had for real content gets a real HTML file at the same
path (/relatos/<slug>/, /autor/, /la-opinion-de-mis-abogados/, /contacto/), with the text in
the HTML, plus sitemap.xml, robots.txt, the RSS feed, Netlify _redirects and netlify.toml.
"""
import html, json, re, shutil, sys
from pathlib import Path

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
ORIGIN = 'https://www.amanecerenelabismo.com'
SITE = 'Amanecer en el Abismo'
# Book links (Ricardo, Dec 17): every link points to /libro on our own domain, which _redirects sends to
# Amazon with a 302, so the target can be changed in one place (replaces bit.ly).
AMAZON = 'https://www.amazon.es/dp/B08S47MXLJ'
# Podcast platforms in the menu (Ricardo, Dec 19)
SPOTIFY = 'https://open.spotify.com/show/1HVgmr5owiamhLKlenZf9r'
IVOOX_SHOW = 'https://www.ivoox.com/podcast-amanecer-abismo_sq_f1742065_1.html'
BOOK = '/libro'
FEED_OLD = 'http://feeds.feedburner.com/AmanecerEnElAbismo'
HERO = 'Una historia de resiliencia narrada en primera persona desde prisión.'
HOME_DESC = ('Amanecer en el Abismo: 71 relatos de Isaac Vidal escritos desde prisión entre 2018 y 2021. '
             'Una historia de resiliencia narrada en primera persona.')
MES = ['ENE', 'FEB', 'MAR', 'ABR', 'MAY', 'JUN', 'JUL', 'AGO', 'SEP', 'OCT', 'NOV', 'DIC']
PAGE_PATH = {'inicio': '/', 'relatos': '/relatos/', 'bio': '/autor/',
             'sentencia': '/la-opinion-de-mis-abogados/', 'contacto': '/contacto/',
             'privacidad': '/privacidad/'}

proto = (SRC / 'index.html').read_text(encoding='utf-8')
CSS = re.search(r'<style>(.*?)</style>', proto, re.S).group(1)
# The prototype is a single page, so its CSS uses relative asset URLs; make them root-absolute for subpages.
CSS = re.sub(r'url\((?![/"\'a-z]+:)["\']?(art|img|fonts)/', r'url(/\1/', CSS)
# Fonts are self-hosted (seo/fonts/, from @fontsource, OFL) so visitors' IPs are not sent to Google.
FONTS = Path(__file__).with_name('fonts')
CSS = (FONTS / 'fonts.css').read_text(encoding='utf-8') + CSS
CSS += ('\n.chk{display:flex;gap:10px;align-items:flex-start;font:400 14px/1.45 var(--sans)}'
        '\n.chk input{min-height:0;width:20px;height:20px;margin:1px 0 0;flex:none;accent-color:#000}'
        '\n.chk a,.legal a{color:inherit;text-decoration:underline}'
        '\n.legal{font:13px/1.5 var(--sans);color:var(--mute);border-top:1px solid #e2e2e2;padding-top:16px}'
        '\nform .btn{border-radius:8px}.pod{margin:28px 0;border:1px solid #e2e2e2;padding:16px;border-radius:12px}.pager a{flex-direction:row;align-items:stretch;padding:0;overflow:hidden;min-width:0}.pager .tx{display:flex;flex-direction:column;justify-content:center;gap:4px;padding:16px 20px;min-width:0;flex:1}.pager small{white-space:nowrap}.pager .th{position:relative;flex:none;width:auto;min-width:72px;aspect-ratio:1/1;align-self:stretch;background:#e3403d}.pager .th img{position:absolute;inset:0;display:block;width:100%;height:100%;object-fit:cover}.pod-play{display:flex;align-items:center;gap:14px;color:#000;text-decoration:none}'
        '.pod-i{flex:none;width:52px;height:52px;border-radius:50%;background:var(--red);position:relative}.pod-i::after{content:"";position:absolute;left:21px;top:16px;border-left:16px solid #000;border-top:10px solid transparent;border-bottom:10px solid transparent}'
        '.pod-play b{display:block;font:500 17px/1.3 var(--sans)}.pod-play small{font:13px/1.4 var(--sans);color:var(--mute)}.pod-play:hover b{text-decoration:underline}'
        '.pod-note{font:12px/1.5 var(--sans);color:var(--mute);margin:12px 0 0}.pod-note a,.ckcfg{color:inherit;text-decoration:underline;font:inherit;background:none;border:0;padding:0;cursor:pointer}'
        '#ckb{position:fixed;left:0;right:0;bottom:0;z-index:40;background:#fff;border-top:2px solid #000;padding:16px 24px;display:flex;flex-wrap:wrap;gap:12px 24px;align-items:center;justify-content:center;font:14px/1.5 var(--sans)}#ckb[hidden]{display:none}'
        '#ckb p{margin:0;max-width:640px}#ckb a{color:inherit;text-decoration:underline}#ckb .ckbtns{display:flex;gap:12px}#ckb .ckopts{display:flex;flex-direction:column;gap:8px;width:100%;max-width:640px}#ckb .ckopts[hidden]{display:none}#ckb label{display:flex;gap:10px;align-items:center;font:15px/1.4 var(--sans)}#ckb input{width:18px;height:18px;min-height:0;padding:0;margin:0;flex:none;accent-color:#000}'
        '#ckb button{min-width:120px;padding:10px 18px;font:500 15px/1 var(--sans);background:#fff;color:#000;border:2px solid #000;border-radius:0;cursor:pointer}#ckb button:hover{background:#000;color:#fff}'
        '@media (max-width:760px){#ckb{justify-content:flex-start;padding-bottom:76px}#ckb .ckbtns{width:100%}#ckb button{flex:1;min-width:0;padding:10px 6px}}'
        '.pod iframe{display:block;width:100%;height:200px;border:0}.pod-yt iframe{height:auto;aspect-ratio:16/9}.bookb{display:grid;grid-template-columns:200px 1fr;gap:28px;align-items:center;margin:40px 0 0;padding:24px;background:#000;color:#fff;border-radius:12px}.bookb-i img{display:block;width:100%;height:auto;border-radius:6px;margin:0}.bookb-k{font:500 12px/1 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:var(--red);margin:0 0 12px}.bookb blockquote{margin:0;padding:0;border:0}.bookb blockquote p{font:italic 400 26px/1.25 var(--serif);color:#fff;margin:0}.bookb-a{font:13px/1.4 var(--sans);color:#a5a5a5;margin:12px 0 20px}.bookb-b{display:inline-flex;align-items:center;gap:8px;min-height:48px;padding:0 24px;background:var(--red);color:#000;font:600 16px/1 var(--sans);text-decoration:none;border-radius:12px}.bookb a.bookb-b{color:#000;text-decoration:none}.bookb-b:hover{background:#fff}.menu .sub{background:#1e1e1e;border:0;border-radius:12px;padding:0;margin:6px 14px 10px 0;max-height:none;overflow:hidden}.menu .subn{padding:12px 12px 10px;border-bottom:1px solid #333}.menu .sub .all{padding:0}.menu .subl{list-style:none;margin:0;padding:2px 12px 4px;max-height:min(34vh,300px);overflow-y:auto;scrollbar-width:thin;scrollbar-color:#555 transparent;position:relative}.menu .subl li+li{border-top:1px solid #2a2a2a}.menu .subl a{font:400 12px/1.35 var(--sans);padding:9px 0}.menu .navf{display:flex;align-items:center;gap:12px;margin-top:14px}.menu .navf>a{width:auto;min-height:0}.menu .navf svg{width:26px;height:26px}.menu .navf .ico{display:block;color:var(--red);line-height:0;transition:color .15s}.menu .navf .ico:hover{color:#fff}.menu .navf svg{display:block}.menu .navf .lg{font:13px/1 var(--sans);color:#9a9a9a;text-decoration:none;margin-left:4px;white-space:nowrap}.menu .navf .lg:hover,.menu .navf .lg[aria-current=page]{color:#fff}.cmts{margin-top:40px;padding-top:24px;border-top:1px solid #e2e2e2;font-family:var(--sans)}.cmts h2{font:500 20px/1.3 var(--sans);margin:0 0 16px}.cmts ol{list-style:none;margin:0;padding:0}.cmt{padding:16px 0;border-bottom:1px solid #eee}.cmt:last-child{border-bottom:0}.cmt-m{margin:0 0 6px;font-size:14px}.cmt-m b{font-weight:600}.cmt-m time{color:var(--mute);margin-left:8px;font-size:13px}.cmt-t p{margin:0 0 8px;font-size:15px;line-height:1.55}.cmt-r{margin:8px 0 0 16px!important;padding-left:16px!important;border-left:2px solid #e2e2e2}.cmt-r .cmt{padding:8px 0;border:0}.cmt-x{font-size:13px;font-style:italic;color:#999;margin:16px 0 0}.cktab{width:100%;border-collapse:collapse;font:13px/1.4 var(--sans);margin:16px 0;display:block;overflow-x:auto}.cktab th,.cktab td{text-align:left;vertical-align:top;border-bottom:1px solid #e2e2e2;padding:8px 10px 8px 0}'
        '\n.legal dl{display:grid;grid-template-columns:max-content 1fr;gap:4px 12px;margin:0}.legal dt{font-weight:500;color:#000}.legal dd{margin:0}'
        # Mobile (Dec 17, Ricardo, v3): round MENU (red, black letters) / CERRAR (white, black letters) button, wording from Figma 26:299 / 26:303, fixed top right 20px
        # from the edges on every page; menu opens full width; subpages drop the cover card;
        # content card 24px from the screen edges, 20px inside.
        '\n@media (max-width:760px){'
        '#fab{top:18px;right:18px;left:auto;width:56px;height:56px;overflow:visible;padding:0;border-radius:0;background:none;z-index:30}'
        '#fab img{display:block;width:60px;height:60px;margin:-2px;max-width:none}#fab .mc,#fab[aria-expanded=true] .mo{display:none}#fab[aria-expanded=true] .mc{display:block}'
        '#nav.open,#nav.open::before,#nav.open .stage,#nav.open .cliff{width:100vw}#nav.open .stage{overflow:hidden}#nav.open .menu .sub.open{display:flex;flex-direction:column;height:360px}#nav.open .menu .subl{flex:1;min-height:0;max-height:none}'
        '.bookb{grid-template-columns:1fr;gap:20px;padding:20px}.bookb-i{max-width:none;width:100%}.bookb-i img{aspect-ratio:5/4;object-fit:cover;object-position:50% 50%}.bookb blockquote p{font-size:23px}.bookb-b{width:100%;justify-content:center}.menu .subl a{display:flex;align-items:center;min-height:40px;padding:6px 0}.menu .navf .ico svg{width:32px;height:32px}.menu .navf .lg{font-size:14px}.wrap{margin-left:24px;width:calc(100% - 48px)}.hero{padding-left:20px;padding-right:20px}'
        '.col{width:100%}.art{padding:0 20px 24px}.art .pic{width:calc(100% + 40px);margin:0 -20px 20px}.art:not(:has(.pic)){padding-top:20px}'
        'body:not([data-page=inicio]) #nav:not(.open){visibility:hidden}body:not([data-page=inicio]) .hero{padding-top:88px}'
        '.card .pic{width:100%;margin:0}'
        # previous/next chapter cards: two columns, one-line titles
        '.pager{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-top:24px}.pager .nx{grid-column:2}.pager a{padding:0;min-width:0}.pager .tx{padding:12px}.pager .th{display:none}'
        '.pager b{font-size:18px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}'
        '\n@media (max-width:760px){.legal dl{grid-template-columns:1fr}.legal dd{margin-bottom:6px}}\n')
C = json.loads((SRC / 'content.json').read_text(encoding='utf-8'))
S = sorted(C['stories'], key=lambda s: int(s['n']))
esc = lambda s: html.escape(str(s), True)


# Book banner at the end of each story: Squarespace had [![alt](image)](bit.ly link), which the content
# extractor turned into a link to the Squarespace image plus stray "](...)" text. Rebuild it as a linked
# local image. Images downloaded once into seo/book-banners/ (map.json: Squarespace URL -> file).
BANNERS = Path(__file__).with_name('book-banners')
BANNER_MAP = json.loads((BANNERS / 'map.json').read_text(encoding='utf-8'))
BANNER_RE = re.compile(r'<a href="(https://images\.squarespace-cdn\.com[^"]*)" rel="noopener">!([^<]*)</a>\]\((https?://[^)]+)\)')


def fix_banner(m):
    f = BANNER_MAP.get(m.group(1))
    if not f:
        raise SystemExit('No local copy for book banner ' + m.group(1))
    return '<a href="%s" rel="noopener"><img loading="lazy" src="/img/%s" alt="%s" width="1000" height="525"></a>' % (
        BOOK if 'bit.ly/amanecerenelabismo' in m.group(3) else m.group(3), f, m.group(2))


# iVoox podcast players (32 stories): the export left them as "Contenido incrustado" links.
# Consent-gated (Ricardo, Dec 17: cookie banner): the iVoox iframe loads only after the reader accepts cookies in the banner;
# choice kept in localStorage 'ck-ivoox' and changeable from any .ckcfg button (pod note, /privacidad/#cookies).
IVOOX_RE = re.compile(r'<p><a href="https://www\.ivoox\.com/player_ej_(\d+)_4_1\.html[^"]*"[^>]*>Contenido incrustado</a></p>')
POD = ('<div class="pod" data-ivoox="{0}"><a class="pod-play" href="https://www.ivoox.com/player_ej_{0}_4_1.html?c1=e63c3d" rel="noopener">'
       '<span class="pod-i" aria-hidden="true"></span><span><b>Escucha este relato</b><small>Al pulsar aceptas las cookies de iVoox</small></span></a>'
       '<p class="pod-note">El reproductor de iVoox usa cookies de terceros y solo se carga si lo pulsas o lo aceptas en el aviso de cookies. '
       '<button type="button" class="ckcfg">Configurar cookies</button> · <a href="/privacidad/#cookies">Más información</a></p></div>')


# One YouTube video (desde-una-celda-te-quiero-contar), same consent gate, youtube-nocookie.com.
YT_RE = re.compile(r'<p><a href="https://www\.youtube\.com/embed/([\w-]+)[^"]*"[^>]*>Contenido incrustado</a></p>')
YT = ('<div class="pod pod-yt"><a class="pod-play" href="https://www.youtube-nocookie.com/embed/{0}" rel="noopener">'
      '<span class="pod-i" aria-hidden="true"></span><span><b>Mira el vídeo</b><small>Al pulsar aceptas las cookies de YouTube</small></span></a>'
      '<p class="pod-note">El reproductor de YouTube usa cookies de terceros y solo se carga si lo pulsas o lo aceptas en el aviso de cookies. '
      '<button type="button" class="ckcfg">Configurar cookies</button> · <a href="/privacidad/#cookies">Más información</a></p></div>')


# End-of-story book promo (Ricardo, Dec 19): the old export left a banner image + a duplicate text link on every story.
# Both are dropped and replaced by one banner with the book photo, a quote and a "Comprar libro" button.
OLD_BOOK_RE = re.compile(r'<figure><a href="/libro"[^>]*><img[^>]*src="/img/libro-[^"]*"[^>]*></a></figure>|<p><a href="/libro"[^>]*>[^<]*</a></p>')
BOOK_BANNER = ('<aside class="bookb" aria-label="El libro"><a class="bookb-i" href="/libro" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true">'
               '<img loading="lazy" src="/img/libro-banner.webp" alt="" width="484" height="630"></a>'
               '<div class="bookb-t"><p class="bookb-k">El libro</p><blockquote><p>«Quiero decirte desde este lugar que no hay muro tan alto '
               'que no te deje volar y soñar.»</p></blockquote><p class="bookb-a">Amanecer en el Abismo · Isaac Vidal</p>'
               '<a class="bookb-b" href="/libro" target="_blank" rel="noopener">Comprar libro <span aria-hidden="true">↗</span></a></div></aside>')

def fix_links(h):
    """Turn the prototype's hash links and relative image paths into real site paths."""
    h = IVOOX_RE.sub(lambda m: POD.format(m.group(1)), h)
    h = YT_RE.sub(lambda m: YT.format(m.group(1)), h)
    h = BANNER_RE.sub(fix_banner, h)
    h = re.sub(r'https?://bit\.ly/amanecerenelabismo', BOOK, h)
    h = re.sub(r'href="#relato-([^"]+)"', r'href="/relatos/\1/"', h)
    h = re.sub(r'href="#(inicio|relatos|bio|sentencia|contacto)"', lambda m: 'href="%s"' % PAGE_PATH[m.group(1)], h)
    return re.sub(r'src="(img|art)/', r'src="/\1/', h)


# Old Squarespace comments, baked in as static read-only HTML (Ricardo, Dec 19: no third-party comment service).
# comments.json is extracted from the Squarespace WordPress export and holds only name, date, text and reply parent:
# never emails or IPs. 167 comments on 59 stories.
COMMENTS = json.load(open(Path(__file__).with_name('comments.json'), encoding='utf-8'))


def comment_text(h):
    h = re.sub(r'(?i)<br\s*/?>', '\n', h)
    h = re.sub(r'(?i)</(p|h\d)>', '\n\n', h)
    t = html.unescape(re.sub(r'<[^>]+>', '', h))
    paras = [re.sub(r'[ \t]+', ' ', x).strip() for x in re.split(r'\n\s*\n', t)]
    return ''.join('<p>%s</p>' % esc(x).replace('\n', '<br>') for x in paras if x)


def comments_html(slug):
    cs = COMMENTS.get(slug) or []
    if not cs:
        return ''
    kids = {}
    for c in cs:
        kids.setdefault(c['parent'], []).append(c)
    ids = {c['id'] for c in cs}

    def one(c):
        y, m, d = c['date'][:10].split('-')
        sub = ''.join(one(k) for k in kids.get(c['id'], []))
        return ('<li class="cmt"><p class="cmt-m"><b>%s</b> <time datetime="%s">%s</time></p><div class="cmt-t">%s</div>%s</li>'
                % (esc(c['name']), c['date'][:10], human({'y': y, 'm': m, 'd': d}), comment_text(c['text']),
                   '<ol class="cmt-r">%s</ol>' % sub if sub else ''))
    top = [c for c in cs if c['parent'] == '0' or c['parent'] not in ids]
    n = len(cs)
    return ('<section class="cmts" aria-labelledby="cmts-h"><h2 id="cmts-h">%d comentario%s</h2><ol>%s</ol>'
            '<p class="cmt-x">Comentarios publicados en la versión anterior del blog. Los comentarios están cerrados.</p></section>'
            % (n, '' if n == 1 else 's', ''.join(one(c) for c in top)))


def text_of(h, n=155):
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()
    if len(t) <= n:
        return t
    return t[:n].rsplit(' ', 1)[0].rstrip(',.;:') + '…'


def iso(s):
    return '%s-%02d-%02d' % (s['y'], int(s['m']), int(s['d']))


def human(s):
    return '%s %s %s' % (int(s['d']), MES[int(s['m']) - 1], s['y'])


def pic(s):
    p = s.get('art') or s.get('img')
    return '/' + p if p else None


def card(s):
    p = pic(s)
    return ('<a class="card" href="/relatos/%s/"><div class="pic">%s</div><div class="meta"><small>Capítulo %s · %s</small>'
            '<b>%s</b></div></a>') % (esc(s['slug']), '<img loading="lazy" src="%s" alt="">' % esc(p) if p else '',
                                      s['n'], human(s), esc(s['t']))


# Brand icons for the menu footer, recoloured to the site red at Ricardo's request (Dec 19, he chose to ignore Spotify's colour rules).
# Spotify glyph: simple-icons (CC0). iVoox isotipo: supplied by Ricardo.
ICON_SPOTIFY = '<svg viewBox="0 0 24 24" width="28" height="28" aria-hidden="true" focusable="false"><path fill="currentColor" d="M12 0C5.4 0 0 5.4 0 12s5.4 12 12 12 12-5.4 12-12S18.66 0 12 0zm5.521 17.34c-.24.359-.66.48-1.021.24-2.82-1.74-6.36-2.101-10.561-1.141-.418.122-.779-.179-.899-.539-.12-.421.18-.78.54-.9 4.56-1.021 8.52-.6 11.64 1.32.42.18.479.659.301 1.02zm1.44-3.3c-.301.42-.841.6-1.262.3-3.239-1.98-8.159-2.58-11.939-1.38-.479.12-1.02-.12-1.14-.6-.12-.48.12-1.021.6-1.141C9.6 9.9 15 10.561 18.72 12.84c.361.181.54.78.241 1.2zm.12-3.36C15.24 8.4 8.82 8.16 5.16 9.301c-.6.179-1.2-.181-1.38-.721-.18-.601.18-1.2.72-1.381 4.26-1.26 11.28-1.02 15.721 1.621.539.3.719 1.02.419 1.56-.299.421-1.02.599-1.559.3z"/></svg>'
ICON_IVOOX = '<svg viewBox="0 0 413 413" width="28" height="28" aria-hidden="true" focusable="false"><path fill="currentColor" d="M332.01 0H80.99C36.2605 0 0 36.2605 0 80.99V332.01C0 376.74 36.2605 413 80.99 413H332.01C376.74 413 413 376.74 413 332.01V80.99C413 36.2605 376.74 0 332.01 0Z"/><path fill="#000" d="M130.58 206.23C142.34 211.74 155.17 215.75 169.05 218.28C155.17 220.81 142.34 224.81 130.58 230.33C108.89 240.51 92.0199 254.64 79.9599 272.72C68.3499 290.14 62.3499 310.23 61.9199 333H136.68C137.07 320.87 139.84 310.27 145.03 301.23C150.65 291.45 158.63 283.95 168.94 278.73C179.25 273.51 191.77 270.89 206.5 270.89C221.23 270.89 233.42 273.5 243.86 278.73C254.3 283.96 262.34 291.38 267.96 301.02C273.17 309.95 275.93 320.62 276.32 332.99H351.07C350.59 310.38 344.59 290.35 333.04 272.9C320.99 254.69 304.12 240.5 282.42 230.32C270.66 224.81 257.83 220.8 243.95 218.27C257.83 215.74 270.66 211.74 282.42 206.22C304.11 196.04 320.98 181.91 333.04 163.83C344.65 146.41 350.65 126.32 351.08 103.55H276.32C275.93 115.68 273.16 126.28 267.97 135.32C262.35 145.1 254.37 152.59 244.06 157.82C233.75 163.04 221.23 165.66 206.5 165.66C191.77 165.66 179.58 163.05 169.14 157.82C158.69 152.6 150.66 145.17 145.04 135.53C139.83 126.6 137.07 115.93 136.68 103.56H61.9299C62.4099 126.17 68.4099 146.2 79.9599 163.65C92.0099 181.86 108.88 196.05 130.58 206.23Z"/><path fill="#000" d="M238.71 56.67C235.64 52.07 231.35 48.47 225.83 45.88C220.31 43.29 213.87 41.99 206.51 41.99C199.15 41.99 192.71 43.29 187.18 45.88C181.66 48.47 177.36 52.07 174.3 56.67C171.23 61.27 169.7 66.64 169.7 72.77C169.7 78.9 171.23 84.19 174.3 88.82C177.37 93.46 181.66 97.07 187.18 99.66C192.7 102.25 199.14 103.54 206.51 103.54C213.88 103.54 220.31 102.24 225.83 99.66C231.35 97.07 235.65 93.47 238.71 88.87C241.78 84.27 243.31 78.94 243.31 72.87C243.31 66.8 241.78 61.26 238.71 56.66V56.67Z"/></svg>'


def menu(cur):
    st = cur.startswith('relato-')
    a = lambda k: ' aria-current="page"' if cur == k else ''
    rel_open = cur == 'relatos' or st
    items = []
    for s in S:
        items.append('<li><a href="/relatos/%s/"%s>%s</a></li>' % (esc(s['slug']), a('relato-' + s['slug']), esc(s['t'])))
    return f"""<li><a href="/"{a('inicio')}>Inicio</a></li>
 <li><a href="{BOOK}" target="_blank" rel="noopener">El libro <span class="ext" aria-label="(abre Amazon)">↗</span></a></li>
 <li><button id="relb" aria-expanded="{'true' if rel_open else 'false'}" aria-controls="sub"{' aria-current="page"' if rel_open else ''}>Los relatos <span class="chev" aria-hidden="true">⌄</span></button>
  <div class="sub{' open' if rel_open else ''}" id="sub"><div class="subn"><a class="all" href="/relatos/"{a('relatos')}>Ver los {len(S)} relatos →</a></div>
  <ul class="subl" id="subl">{''.join(items)}</ul></div></li>
 <li><a href="/autor/"{a('bio')}>Bio</a></li>
 <li><a href="/la-opinion-de-mis-abogados/"{a('sentencia')}>La sentencia</a></li>
 <li><a href="/contacto/"{a('contacto')}>Contacto</a></li>
 <li class="navf"><a class="ico" href="{SPOTIFY}" target="_blank" rel="noopener" aria-label="Podcast en Spotify">{ICON_SPOTIFY}</a><a class="ico" href="{IVOOX_SHOW}" target="_blank" rel="noopener" aria-label="Podcast en iVoox">{ICON_IVOOX}</a><a class="lg" href="/privacidad/"{a('privacidad')}>Aviso legal</a></li>"""

SCRIPT = '''<script>
{
const $=i=>document.getElementById(i),nav=$('nav'),fab=$('fab'),scrim=$('scrim'),book=$('book'),menu=$('menu');
const mobile=()=>matchMedia('(max-width:760px)').matches,home=document.body.dataset.page==='inicio';
const sub=$('sub'),subl=$('subl'),c=subl.querySelector('[aria-current]');
if(mobile()){sub.classList.remove('open');$('relb').setAttribute('aria-expanded','false')}
else if(c)subl.scrollTop=c.offsetTop-subl.clientHeight/2;
function fitSub(){const st=nav.querySelector('.stage');if(mobile()){subl.style.maxHeight='';st.style.height=nav.classList.contains('open')?Math.max(innerHeight,Math.ceil(menu.getBoundingClientRect().bottom-st.getBoundingClientRect().top)+40)+'px':'';return}st.style.height='';if(!sub.classList.contains('open'))return;subl.style.maxHeight='';const over=menu.getBoundingClientRect().bottom-nav.getBoundingClientRect().top-innerHeight+24;if(over>0)subl.style.maxHeight=Math.max(112,subl.clientHeight-over)+'px'}
fitSub();if(c&&!mobile())subl.scrollTop=c.offsetTop-subl.clientHeight/2;addEventListener('resize',fitSub);$('relb').addEventListener('click',()=>requestAnimationFrame(fitSub));
function fitBand(){const b=$('band'),hb=document.querySelector('.hero').getBoundingClientRect().bottom+scrollY;
 const col=document.querySelector('.col'),ov=col.firstElementChild&&col.firstElementChild.matches('.art,.grid')?(mobile()?32:56):0;
 b.style.height=(mobile()?(home?Math.max(494,hb+16+ov):hb+16+ov):Math.max(400,hb+ov))+'px';
 col.style.marginTop=(parseFloat(b.style.height)-hb+(ov?-ov:(mobile()?24:47)))+'px'}
function setOpen(o,kb){if(!mobile())return;
 nav.classList.toggle('open',o);scrim.classList.toggle('on',o);
 fab.setAttribute('aria-expanded',o);fab.setAttribute('aria-label',o?'Cerrar menú':'Abrir menú');book.setAttribute('aria-expanded',o);
 document.body.style.overflow=o?'hidden':'';
 fitSub();if(o){nav.scrollTop=0;if(kb)setTimeout(()=>menu.querySelector('a')?.focus(),80)}onScroll()}
book.addEventListener('click',e=>{if(!mobile())return;if(!nav.classList.contains('open')){e.preventDefault();setOpen(true,e.detail===0)}else setOpen(false)});
fab.addEventListener('click',e=>setOpen(!nav.classList.contains('open'),e.detail===0));
scrim.addEventListener('click',()=>setOpen(false));
const GA='G-981XEWG64K',CK='ck';
const ck=()=>{try{return JSON.parse(localStorage.getItem(CK))}catch(_){return null}};
let gaOn=false;
function loadGA(){if(gaOn)return;gaOn=true;window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};gtag('js',new Date());gtag('config',GA,{allow_google_signals:false,allow_ad_personalization_signals:false});const s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id='+GA;document.head.append(s)}
function loadPods(){document.querySelectorAll('.pod').forEach(p=>{const a=p.querySelector('.pod-play');if(!a)return;const f=document.createElement('iframe');f.src=a.href;f.title=p.classList.contains('pod-yt')?'Vídeo en YouTube':'Podcast en iVoox';f.allow='autoplay; encrypted-media; picture-in-picture';f.allowFullscreen=true;f.loading='lazy';f.setAttribute('scrolling','no');p.replaceChildren(f)})}
function apply(){const c=ck()||{};if(c.a)loadGA();if(c.e)loadPods();const st=$('ckst');if(st)st.textContent='analítica '+(c.a?'aceptada':c.a===false?'rechazada':'sin elegir')+' · podcasts y vídeos '+(c.e?'aceptados':c.e===false?'rechazados':'sin elegir')}
function save(a,e){const o=ck()||{};try{localStorage.setItem(CK,JSON.stringify({a,e,t:Date.now()}))}catch(_){}
 if(o.a&&!a){window['ga-disable-'+GA]=true;const h=location.hostname;document.cookie.split(';').map(c=>c.split('=')[0].trim()).filter(n=>/^_ga/.test(n)).forEach(n=>['',h,'.'+h.replace(/^www\\./,'')].forEach(d=>{document.cookie=n+'=;Max-Age=0;path=/'+(d?';domain='+d:'')}))}
 if(o.e&&!e&&document.querySelector('.pod iframe'))return location.reload();apply()}
function banner(cfg){let b=$('ckb');if(!b){b=document.createElement('div');b.id='ckb';b.setAttribute('role','dialog');b.setAttribute('aria-label','Preferencias de cookies');
 b.innerHTML='<p>Con tu permiso usamos Google Analytics para saber cuántas personas leen los relatos. Los podcasts (iVoox) y vídeos (YouTube) instalan sus propias cookies. Nada de esto se carga si no lo aceptas. <a href="/privacidad/#cookies">Más información</a></p>'
 +'<div class="ckopts" hidden><label><input type="checkbox" id="cka"> Analítica (Google Analytics)</label><label><input type="checkbox" id="cke"> Podcasts y vídeos (iVoox, YouTube)</label></div>'
 +'<div class="ckbtns"><button type="button" data-ck="no">Rechazar</button><button type="button" data-ck="cfg">Configurar</button><button type="button" data-ck="yes">Aceptar</button></div>';document.body.append(b)}
 const c=ck()||{},o=b.querySelector('.ckopts'),g=b.querySelector('[data-ck=cfg],[data-ck=save]');$('cka').checked=!!c.a;$('cke').checked=!!c.e;o.hidden=!cfg;g.dataset.ck=cfg?'save':'cfg';g.textContent=cfg?'Guardar':'Configurar';
 b.hidden=false;(cfg?$('cka'):b.querySelector('[data-ck]')).focus()}
document.addEventListener('click',e=>{const a=e.target.closest('.pod-play');if(a){e.preventDefault();const c=ck()||{};c.e?loadPods():save(c.a===undefined?null:c.a,true);return}
 const c=e.target.closest('[data-ck]');if(c){const v=c.dataset.ck;if(v==='cfg')return banner(true);$('ckb').hidden=true;
  v==='yes'?save(true,true):v==='no'?save(false,false):save($('cka').checked,$('cke').checked);return}
 if(e.target.closest('.ckcfg'))banner(true)});
apply();{const c=ck();if(!c||c.a==null)banner(false)}
addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('open')){setOpen(false);fab.focus()}});
menu.addEventListener('click',e=>{if(e.target.closest('#relb')){const o=!sub.classList.contains('open');sub.classList.toggle('open',o);$('relb').setAttribute('aria-expanded',o)}});
function onScroll(){fab.classList.toggle('on',mobile())}
addEventListener('scroll',onScroll,{passive:true});
addEventListener('resize',()=>{if(!mobile())setOpen(false);onScroll();fitBand()});
book.setAttribute('aria-controls','nav');fitBand();onScroll();addEventListener('load',fitBand);
}
</script>'''


def page(path, cur, title, desc, h1, kick, view, og_img=None, jsonld=None, og_type='website', robots=None):
    url = ORIGIN + path
    full_title = title if title == SITE else '%s — %s' % (title, SITE)
    meta = [f'<title>{esc(full_title)}</title>',
            f'<meta name="description" content="{esc(desc)}">',
            f'<link rel="canonical" href="{url}">',
            f'<link rel="alternate" type="application/rss+xml" title="{SITE}" href="{ORIGIN}/relatos/feed.xml">',
            f'<meta property="og:site_name" content="{SITE}">',
            f'<meta property="og:locale" content="es_ES">',
            f'<meta property="og:type" content="{og_type}">',
            f'<meta property="og:url" content="{url}">',
            f'<meta property="og:title" content="{esc(title)}">',
            f'<meta property="og:description" content="{esc(desc)}">',
            '<meta name="twitter:card" content="%s">' % ('summary_large_image' if og_img else 'summary')]
    if og_img:
        meta.append(f'<meta property="og:image" content="{ORIGIN}{esc(og_img)}">')
    if robots:
        meta.append(f'<meta name="robots" content="{robots}">')
    if jsonld:
        meta.append('<script type="application/ld+json">%s</script>' % json.dumps(jsonld, ensure_ascii=False).replace('</', '<\\/'))
    head = '\n'.join(meta)
    return f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{head}
<link rel="preload" href="/fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/instrument-serif-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<style>{CSS}</style>
</head>
<body data-page="{cur}">
<div class="band" id="band" aria-hidden="true"></div>
<div id="scrim" aria-hidden="true"></div>
<button id="fab" aria-label="Abrir menú" aria-expanded="false" aria-controls="nav"><img class="mo" src="/art/btn-menu-56.svg" width="60" height="60" alt=""><img class="mc" src="/art/btn-close-56.svg" width="60" height="60" alt=""></button>
<nav id="nav" aria-label="Principal">
 <div class="stage">
  <img class="cliff" src="/art/nav.svg" alt="" width="360" height="1384">
  <a class="book" id="book" href="/" aria-label="Amanecer en el abismo, de Isaac Vidal: inicio">
   <img class="bd" src="/art/dot.svg" alt="">
   <img class="bc" src="/art/book-cliff.svg" alt="">
   <img class="bs" src="/art/static.webp" alt="">
   <img class="bn" src="/art/book-name.svg" alt="">
  </a>
  <ul class="menu" id="menu">{menu(cur)}</ul>
 </div>
</nav>
<main>
 <div class="wrap">
  <header class="hero"><p class="k" id="kick"{'' if kick else ' hidden'}>{esc(kick or '')}</p><h1 id="ttl">{esc(h1)}</h1></header>
  <div class="col" id="view">{view}</div>
 </div>
</main>
{SCRIPT}
</body>
</html>
'''


def write(path, content):
    f = OUT / path.lstrip('/') / 'index.html' if path.endswith('/') else OUT / path.lstrip('/')
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(content, encoding='utf-8')


if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir(parents=True)
for d in ('art', 'img'):
    shutil.copytree(SRC / d, OUT / d)
shutil.copy(Path(__file__).with_name('libro-banner.webp'), OUT / 'img' / 'libro-banner.webp')
for f in BANNERS.glob('*.webp'):
    shutil.copy(f, OUT / 'img' / f.name)
for f in ('btn-menu-56.svg', 'btn-close-56.svg'):
    shutil.copy(Path(__file__).with_name(f), OUT / 'art' / f)
shutil.copytree(FONTS, OUT / 'fonts', ignore=shutil.ignore_patterns('fonts.css'))

PERSON = {'@type': 'Person', 'name': 'Isaac Vidal', 'url': ORIGIN + '/autor/'}

# Home
write('/', page('/', 'inicio', SITE, HOME_DESC, HERO, None,
                '<div class="grid">%s</div><div class="more"><a class="btn" href="/relatos/">Ver los %d relatos</a></div>' % (''.join(card(s) for s in S[:6]), len(S)),
                og_img=pic(S[0]),
                jsonld={'@context': 'https://schema.org', '@type': 'WebSite', 'name': SITE, 'url': ORIGIN + '/', 'inLanguage': 'es', 'author': PERSON}))

# Story index
years = sorted({s['y'] for s in S})
write('/relatos/', page('/relatos/', 'relatos', 'Los relatos',
                        'Los %d relatos de Amanecer en el Abismo, escritos por Isaac Vidal desde prisión entre 2018 y 2021, en orden de publicación.' % len(S),
                        'Los relatos', '%d capítulos · 2018–2021' % len(S),
                        ''.join('<h2 class="year">%s</h2><div class="grid">%s</div>' % (y, ''.join(card(s) for s in S if s['y'] == y)) for y in years)))

# Stories
for i, s in enumerate(S):
    p, n, img = (S[i - 1] if i else None), (S[i + 1] if i + 1 < len(S) else None), pic(s)
    body = OLD_BOOK_RE.sub('', fix_links(s['html'])) + BOOK_BANNER
    pager = ''
    th = lambda x: '<span class="th"><img src="%s" alt="" loading="lazy"></span>' % esc(pic(x)) if pic(x) else ''
    if p: pager += '<a href="/relatos/%s/" title="%s">%s<span class="tx"><small>← Capítulo %s</small><b>%s</b></span></a>' % (esc(p['slug']), esc(p['t']), th(p), p['n'], esc(p['t']))
    if n: pager += '<a class="nx" href="/relatos/%s/" title="%s"><span class="tx"><small>Capítulo %s →</small><b>%s</b></span>%s</a>' % (esc(n['slug']), esc(n['t']), n['n'], esc(n['t']), th(n))
    view = '<article class="art">%s<div class="body">%s</div>%s</article><nav class="pager" aria-label="Capítulos">%s</nav>' % (
        '<div class="pic"><img src="%s" alt=""></div>' % esc(img) if img else '', body, comments_html(s['slug']), pager)
    path = '/relatos/%s/' % s['slug']
    ld = {'@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': s['t'], 'datePublished': iso(s),
          'author': PERSON, 'inLanguage': 'es', 'mainEntityOfPage': ORIGIN + path,
          'isPartOf': {'@type': 'Blog', 'name': SITE, 'url': ORIGIN + '/relatos/'}}
    if img: ld['image'] = ORIGIN + img
    if COMMENTS.get(s['slug']): ld['commentCount'] = len(COMMENTS[s['slug']])
    write(path, page(path, 'relato-' + s['slug'], s['t'], text_of(s['html']), s['t'], 'Capítulo %s · %s' % (s['n'], human(s)),
                     view, og_img=img, jsonld=ld, og_type='article'))

# Bio and sentencia (same paths as the old site)
write('/autor/', page('/autor/', 'bio', 'Isaac Vidal', text_of(C['pages']['bio']), 'Isaac Vidal', 'Bio',
                      '<article class="art body">%s</article>' % fix_links(C['pages']['bio']),
                      jsonld={'@context': 'https://schema.org', '@type': 'ProfilePage', 'mainEntity': PERSON}))
write('/la-opinion-de-mis-abogados/', page('/la-opinion-de-mis-abogados/', 'sentencia', 'La opinión de mis abogados',
                                          text_of(C['pages']['sentencia']), 'La opinión de mis abogados', 'La sentencia',
                                          '<article class="art body">%s</article>' % fix_links(C['pages']['sentencia'])))

# Contact form, handled by Netlify Forms (detected at deploy from this static HTML)
FORM = '''<article class="art"><form name="contacto" method="POST" action="/contacto/gracias/" data-netlify="true" netlify-honeypot="empresa">
  <input type="hidden" name="form-name" value="contacto"><p hidden><label>No rellenar<input name="empresa"></label></p>
  <div class="two"><label for="fn">Nombre<input id="fn" name="nombre" autocomplete="given-name" required></label><label for="ln">Apellidos<input id="ln" name="apellidos" autocomplete="family-name" required></label></div>
  <label for="em">Email<input id="em" name="email" type="email" autocomplete="email" required></label>
  <label for="ms">Mensaje<textarea id="ms" name="mensaje" required></textarea></label>
  <div><button class="btn" type="submit">Enviar mensaje</button></div>
  <p class="legal">Usaremos tus datos solo para responder a tu mensaje. Más información en la <a href="/privacidad/">política de privacidad</a>.</p></form></article>'''
write('/contacto/', page('/contacto/', 'contacto', 'Contacto', 'Escribe a Isaac Vidal, autor de Amanecer en el Abismo, a través de este formulario.',
                         'Puedes contactarme a través de este formulario', 'Contacto', FORM))
write('/contacto/gracias/', page('/contacto/gracias/', 'contacto', 'Mensaje enviado', 'Gracias por tu mensaje.', 'Gracias por tu mensaje',
                                 'Contacto', '<article class="art body"><p>Tu mensaje ha llegado. <a href="/relatos/">Volver a los relatos</a>.</p></article>',
                                 robots='noindex'))

# Newsletter removed (client decision, Dec 18: no newsletter is sent). /suscribete/ 301s to /relatos/ in _redirects.

# Legal notice + privacy policy (client decisions Dec 18: titular Isaac Vidal Sánchez, personal non-commercial blog,
# no NIF/address, contact form only, book sold on Amazon, no newsletter).
CONTACT_EMAIL = 'isaac@amanecerenelabismo.com'
PRIV = f'''<article class="art body">
<p><i>Última actualización: 18 de diciembre de 2026.</i></p>
<h2>1. Titular y responsable del tratamiento</h2>
<p>Esta web es el blog personal de Isaac Vidal Sánchez, sin actividad comercial. Para cualquier consulta o para ejercer tus derechos puedes escribir a <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>.</p>
<h2>2. Qué datos tratamos y para qué</h2>
<p><b>Formulario de contacto.</b> Nombre, apellidos, email y el mensaje que envías, con el único fin de responder a tu consulta. Base legal: tu consentimiento al enviar el formulario (art. 6.1.a del RGPD). Conservamos estos datos solo el tiempo necesario para responderte y atender la conversación que se derive, y después los borramos.</p>
<p><b>Analítica.</b> Si lo aceptas en el aviso de cookies, Google Analytics recoge datos estadísticos de uso, de forma anonimizada: Google Analytics 4 no registra ni almacena direcciones IP, y tenemos desactivadas las señales de Google y la personalización de anuncios. Base legal: tu consentimiento (art. 6.1.a del RGPD). Ver la sección de cookies.</p>
<p><b>Compra del libro.</b> El libro se compra directamente en Amazon. Esta web no recoge ningún dato de compra ni de pago; ese tratamiento lo hace Amazon conforme a su propia política de privacidad.</p>
<p><b>Comentarios antiguos.</b> Bajo algunos relatos se conservan los comentarios que sus autores publicaron en la versión anterior del blog, con el nombre que indicaron, la fecha y el texto. No se publican emails ni direcciones IP. Los comentarios están cerrados. Base legal: nuestro interés legítimo en conservar la conversación pública del blog (art. 6.1.f del RGPD). Si escribiste un comentario y quieres que se retire o se corrija, escribe a <a href=\"mailto:{CONTACT_EMAIL}\">{CONTACT_EMAIL}</a> y lo haremos.</p>
<p>No enviamos newsletter, no tomamos decisiones automatizadas ni elaboramos perfiles con tus datos.</p>
<h2>3. A quién se comunican</h2>
<p>No vendemos ni cedemos tus datos. Los tratan, por nuestra cuenta, los proveedores necesarios para que la web funcione:</p>
<ul><li>Netlify, Inc. (Estados Unidos), que aloja esta web y recibe el formulario de contacto.</li>
<li>Google Ireland Ltd., para la analítica, solo si la aceptas.</li></ul>
<p>Cuando un proveedor está fuera del Espacio Económico Europeo, la transferencia se ampara en el Marco de Privacidad de Datos UE-EE. UU. o en las cláusulas contractuales tipo aprobadas por la Comisión Europea.</p>
<h2>4. Tus derechos</h2>
<p>Puedes ejercer tus derechos de acceso, rectificación, supresión, oposición, limitación del tratamiento y portabilidad, y retirar tu consentimiento en cualquier momento, escribiendo a <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>.</p>
<p>Si crees que no hemos tratado bien tus datos, puedes reclamar ante la Agencia Española de Protección de Datos (<a href="https://www.aepd.es" rel="noopener">www.aepd.es</a>).</p>
<h2 id="cookies">5. Cookies</h2>
<p>Las tipografías se sirven desde este mismo servidor, sin conexiones a terceros. Esta web no usa cookies de publicidad. Solo usa las cookies de terceros de la tabla, y únicamente si las aceptas en el aviso de cookies, que ofrece aceptar, rechazar o configurar por categoría con la misma facilidad.</p>
<table class="cktab"><thead><tr><th>Categoría</th><th>Proveedor</th><th>Cookies</th><th>Finalidad</th><th>Duración</th></tr></thead><tbody>
<tr><td>Analítica</td><td>Google Analytics 4 (Google Ireland Ltd.)</td><td>_ga, _ga_981XEWG64K</td><td>Contar visitas y saber qué relatos se leen, de forma estadística</td><td>2 años</td></tr>
<tr><td>Podcasts</td><td>iVoox (Ivoox Global Podcasting, S.L.)</td><td>Las que defina iVoox en su reproductor</td><td>Reproducir el podcast de algunos relatos</td><td>Según la política de iVoox</td></tr>
<tr><td>Vídeos</td><td>YouTube (Google Ireland Ltd.), modo de privacidad mejorada</td><td>Las que defina YouTube al reproducir</td><td>Reproducir el vídeo de un relato</td><td>Según la política de Google</td></tr>
</tbody></table>
<p>Google puede tratar datos en Estados Unidos; la transferencia se ampara en el Marco de Privacidad de Datos UE-EE. UU., en el que Google está certificado. Más información en la política de privacidad de Google y en la de iVoox.</p>
<p>Si no aceptas, no se carga Google Analytics ni se establece ninguna conexión con iVoox ni con YouTube. También puedes cargar un podcast o un vídeo concreto pulsando sobre él, lo que equivale a aceptar solo esa categoría.</p>
<p>Tu elección se guarda solo en tu navegador (almacenamiento local, clave «ck»), sin cookies. Estado actual: <b id="ckst">sin elegir</b>. <button type="button" class="ckcfg">Cambiar preferencias de cookies</button></p>
<p>Si retiras el consentimiento de analítica, borramos las cookies _ga de este sitio. Las cookies que iVoox o YouTube ya hubieran instalado puedes borrarlas desde la configuración de tu navegador.</p>
</article>'''
write('/privacidad/', page('/privacidad/', 'privacidad', 'Política de privacidad',
                           'Aviso legal, privacidad y cookies de Amanecer en el Abismo, el blog de Isaac Vidal Sánchez.',
                           'Aviso legal y política de privacidad', 'Aviso legal', PRIV))

# 404 (Netlify serves /404.html with a 404 status)
(OUT / '404.html').write_text(page('/404.html', 'inicio', 'Página no encontrada', 'Esta página no existe.', 'Esta página no existe', None,
                                   '<article class="art body"><p>Puede que el enlace sea antiguo. <a href="/relatos/">Ver los %d relatos</a>.</p></article>' % len(S),
                                   robots='noindex'), encoding='utf-8')

# sitemap.xml: only indexable URLs
urls = [('/', None), ('/relatos/', iso(S[-1]))] + [('/relatos/%s/' % s['slug'], iso(s)) for s in S] + \
       [('/autor/', None), ('/la-opinion-de-mis-abogados/', None), ('/contacto/', None),
        ('/privacidad/', None)]
(OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n' % '\n'.join(
    '  <url><loc>%s%s</loc>%s</url>' % (ORIGIN, u, '<lastmod>%s</lastmod>' % m if m else '') for u, m in urls), encoding='utf-8')
(OUT / 'robots.txt').write_text('User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n' % ORIGIN, encoding='utf-8')

# RSS feed: point FeedBurner's source here after launch
def rfc822(s):
    import datetime, email.utils
    return email.utils.format_datetime(datetime.datetime(int(s['y']), int(s['m']), int(s['d']), 9, 0, tzinfo=datetime.timezone.utc))
items = ''.join('''
<item><title>%s</title><link>%s/relatos/%s/</link><guid isPermaLink="true">%s/relatos/%s/</guid><pubDate>%s</pubDate><dc:creator>Isaac Vidal</dc:creator><description>%s</description><content:encoded><![CDATA[%s]]></content:encoded></item>''' % (
    esc(s['t']), ORIGIN, s['slug'], ORIGIN, s['slug'], rfc822(s), esc(text_of(s['html'])),
    re.sub(r'(href|src)="/', r'\1="%s/' % ORIGIN, fix_links(s['html'])).replace(']]>', ']]]]><![CDATA[>')) for s in reversed(S))
(OUT / 'relatos').mkdir(exist_ok=True)
(OUT / 'relatos' / 'feed.xml').write_text('''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:atom="http://www.w3.org/2005/Atom">
<channel><title>%s</title><link>%s/</link><description>%s</description><language>es</language>
<atom:link href="%s/relatos/feed.xml" rel="self" type="application/rss+xml"/>%s
</channel></rss>
''' % (SITE, ORIGIN, esc(HOME_DESC), ORIGIN, items), encoding='utf-8')

# Netlify: _redirects from the URL map, plus netlify.toml
import csv
red = ['# Generated from seo/redirect-map.csv. Old Squarespace URLs with no page on the new site.',
       '# Apex to www is handled by Netlify when www is the primary domain.']
red.append('/libro  %s  302!' % AMAZON)
red.append('/suscribete/*  /relatos/  301!')  # newsletter page removed Dec 18  # temporary on purpose: the book link can be repointed
for row in csv.DictReader(open(Path(__file__).with_name('redirect-map.csv'), encoding='utf-8')):
    if row['action'] != '301':
        continue
    old = row['old_url'].replace(ORIGIN, '')
    red.append('%s  %s  301!' % (old, row['new_path']))
    dec = __import__('urllib.parse').parse.unquote(old)
    if dec != old and '#' not in dec:
        red.append('%s  %s  301!' % (dec, row['new_path']))
# Jung archetype gallery pages on Squarespace (/heroe/<id>, /cuidador/<id>, ...) all fold into the story.
for arq in ['cuidador','heroe','bufn','explorador','mago','rebelde','amante','sabio','creativo','ciudadano','soberano','inocente']:
    red.append('/%s/*  /relatos/los-arquetipos-de-jung-y-la-resiliencia/  301!' % arq)
red.append('/relatos/tag/*  /relatos/  301!')
red.append('/relatos/category/*  /relatos/  301!')
(OUT / '_redirects').write_text('\n'.join(red) + '\n', encoding='utf-8')
(OUT / 'netlify.toml').write_text('''# Site is pre-built: publish this folder as is.
[build]
  publish = "."

[[headers]]
  for = "/img/*"
  [headers.values]
    Cache-Control = "public, max-age=31536000, immutable"

[[headers]]
  for = "/fonts/*"
  [headers.values]
    Cache-Control = "public, max-age=31536000, immutable"

[[headers]]
  for = "/art/*"
  [headers.values]
    Cache-Control = "public, max-age=604800"

[[headers]]
  for = "/relatos/feed.xml"
  [headers.values]
    Content-Type = "application/rss+xml; charset=utf-8"
''', encoding='utf-8')

print('pages:', len(list(OUT.rglob('index.html'))), 'sitemap urls:', len(urls), 'redirect lines:', len(red) - 2)
