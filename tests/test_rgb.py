import json
import rgb

def test_checksums_contra_capturas():
    assert rgb.packet([14, 255, 0, 0], 7)[7] == 0xF2
    assert rgb.packet([7, 1, 4, 4, 7, 255, 0, 0], 8)[8] == 0xE9
    assert len(rgb.packet([14], 7)) == 64

def test_guarda_y_restaura(tmp_path, monkeypatch):
    monkeypatch.setattr(rgb, "SAVED", str(tmp_path / "s.json"))
    k, sent = rgb.X68(), []
    k.fd = 0
    k.send = sent.append
    k.read = lambda cmd: bytes([cmd, 4, 3, 2, 1, 9, 8, 7])
    k.color((1, 2, 3))
    assert json.load(open(rgb.SAVED)) == [4, 3, 2, 1, 9, 8, 7]
    k.restore()
    assert sent[-1][:8] == bytes([7, 4, 3, 2, 1, 9, 8, 7])
    assert not (tmp_path / "s.json").exists()

def test_color_normal_del_portatil(tmp_path, monkeypatch):
    cfg = tmp_path / "c.json"
    cfg.write_text('{"laptop_normal": "#ff8000"}')
    monkeypatch.setattr(rgb, "CONFIG", str(cfg))
    a, got = rgb.Asus(), []
    a.color = got.append
    a.restore()
    assert got == [bytes([255, 128, 0])]
