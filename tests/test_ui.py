from pathlib import Path
import pytest
sync = pytest.importorskip("playwright.sync_api")

@pytest.mark.parametrize("size", [(800, 450), (450, 800), (2560, 1080)])
def test_interfaz_sin_errores(size):
    html = (Path(__file__).parents[1] / "ui.html").read_text(encoding="utf-8")
    lines = [[0, "uno"], [1, "una palabra_extraordinariamente_larga"], [2, ""],
             [3, "coro que vuelve"], [4, "coro que vuelve"], [5, "a b c d e f g h i j k l m n"]]
    with sync.sync_playwright() as p:
        b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        page = b.new_page(viewport={"width": size[0], "height": size[1]})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.route("https://fonts.googleapis.com/**", lambda r: r.abort())
        page.set_content(html)
        for pos in (0, 1, 2, 3, 4, 5, 30):
            page.evaluate("s=>{update(s);beat()}", {"id": "x", "title": "t", "artist": "a", "cover": "",
                          "colors": ["#111111", "#333333", "#ffaa00", "#00aaff"], "lines": lines, "pos": pos})
            page.wait_for_timeout(250)
        b.close()
    assert not errors
