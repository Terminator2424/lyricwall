import json
from PIL import Image
import core

def test_letra_sincronizada(monkeypatch):
    body = {"syncedLyrics": "[00:01.50]uno\n[01:02.00] dos\n[01:05]"}
    monkeypatch.setattr(core, "_get", lambda url: json.dumps(body).encode())
    assert core.lyrics("t", "a", "b", 100) == [[1.5, "uno"], [62.0, "dos"], [65.0, ""]]

def test_busqueda_descarta_otra_duracion(monkeypatch):
    def fake(url):
        if "/get?" in url:
            raise OSError("404")
        return json.dumps([{"syncedLyrics": "[00:01]mal", "duration": 300},
                           {"syncedLyrics": "[00:01]bien", "duration": 101}]).encode()
    monkeypatch.setattr(core, "_get", fake)
    assert core.lyrics("t", "a", "b", 100) == [[1.0, "bien"]]

def test_sin_red(monkeypatch):
    def fail(url):
        raise OSError
    monkeypatch.setattr(core, "_get", fail)
    assert core.lyrics("t", "a", "b", 100) == []

def test_portada(tmp_path):
    f = tmp_path / "c.png"
    Image.new("RGB", (64, 64), (200, 40, 60)).save(f)
    colors, data = core.cover(f.as_uri())
    assert len(colors) == 4 and all(len(c) == 7 for c in colors)
    r, g, b = (int(colors[1][i:i+2], 16) for i in (1, 3, 5))
    assert r > g and r > b
    assert data.startswith("data:image/jpeg;base64,")

def test_portada_invalida():
    assert core.cover("") == (core.DEFAULT, "")
