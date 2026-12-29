"""Lógica portable (Linux/Windows): letras y colores."""
import colorsys, io, json, re, urllib.parse, urllib.request
from PIL import Image

UA = {"User-Agent": "lyricwall/0.1"}
DEFAULT = ["#1a0b3b", "#7b2ff7", "#ffa14a", "#2fd4ff"]

def _get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=10) as r:
        return r.read()

def lyrics(title, artist, album, seconds):
    """[[segundo, texto], ...] desde LRCLIB; [] si no hay letra sincronizada."""
    base = "https://lrclib.net/api/"
    q = {"track_name": title, "artist_name": artist}
    lrc = None
    try:
        exact = dict(q, album_name=album, duration=round(seconds))
        lrc = json.loads(_get(base + "get?" + urllib.parse.urlencode(exact))).get("syncedLyrics")
    except Exception:
        pass
    if not lrc:
        try:
            found = json.loads(_get(base + "search?" + urllib.parse.urlencode(q)))
            ok = [x for x in found if x.get("syncedLyrics")
                  and (not seconds or abs(x.get("duration", 0) - seconds) < 4)]
            lrc = ok[0]["syncedLyrics"] if ok else ""
        except Exception:
            return []
    return [[int(m) * 60 + float(s), t.strip()]
            for m, s, t in re.findall(r"\[(\d+):(\d+(?:\.\d+)?)\](.*)", lrc)]

def _hex(h, l, s):
    return "#%02x%02x%02x" % tuple(int(c * 255) for c in colorsys.hls_to_rgb(h % 1, l, s))

def palette(art_url):
    """[fondo oscuro, fondo vivo, acento 1, acento 2] sacados de la portada."""
    try:
        img = Image.open(io.BytesIO(_get(art_url))).convert("RGB").resize((96, 96))
        q = img.quantize(8)
        rgb = q.getpalette()
        cols = []
        for n, i in q.getcolors():
            h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in rgb[i*3:i*3+3]))
            cols.append((n, h, l, s))
        score = lambda c: c[3] * (1 - abs(c[2] - .5)) * c[0] ** .5
        vivid = sorted(cols, key=score, reverse=True)
        main = vivid[0]
        if main[3] < .12:  # portada en blanco y negro
            return ["#0c0c0e", "#4a4a55", "#ffffff", "#c9c9d6"]
        other = next((c for c in vivid[1:] if c[3] > .2 and
                      min(abs(c[1]-main[1]), 1-abs(c[1]-main[1])) > .08), None)
        h2 = other[1] if other else main[1] + .12
        dom = max(cols)
        return [_hex(dom[1], .12, min(dom[3], .8)), _hex(main[1], .38, max(main[3], .6)),
                _hex(h2, .64, .95), _hex(h2 + .42, .66, .9)]
    except Exception:
        return DEFAULT
