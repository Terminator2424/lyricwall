"""Lógica portable (Linux/Windows): letras y colores."""
import base64, colorsys, io, json, re, urllib.parse, urllib.request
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

def _lum(c):
    return (.299*c[0]+.587*c[1]+.114*c[2])/255

def _fit(c, target):
    """Ajusta solo el brillo, conservando el tono de la portada."""
    h,l,s=colorsys.rgb_to_hls(*(v/255 for v in c))
    return "#%02x%02x%02x" % tuple(int(v*255) for v in colorsys.hls_to_rgb(h,target(l),s))

def cover(art_url):
    """(colores, portada como data URL)."""
    try:
        img=Image.open(io.BytesIO(_get(art_url))).convert("RGB")
        img.thumbnail((480,480))
        buf=io.BytesIO(); img.save(buf,"JPEG",quality=80)
        q=img.resize((96,96)).quantize(8); p=q.getpalette()
        cols=[(n,tuple(p[i*3:i*3+3])) for n,i in sorted(q.getcolors(),reverse=True)]
        bg=cols[0][1]
        rest=sorted(cols[1:],key=lambda c:(max(c[1])-min(c[1])+abs(_lum(c[1])-_lum(bg))*200)*c[0]**.4,reverse=True)
        a=rest[0][1] if rest else (255,255,255)
        b=rest[1][1] if len(rest)>1 else a
        second=cols[1][1] if len(cols)>1 else bg
        light=lambda l:max(l,.62)
        return ([_fit(bg,lambda l:min(l,.3)),_fit(second,lambda l:min(max(l,.2),.45)),_fit(a,light),_fit(b,light)],
                "data:image/jpeg;base64,"+base64.b64encode(buf.getvalue()).decode())
    except Exception as e:
        print("portada:",e,flush=True)
        return DEFAULT,""
