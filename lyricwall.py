#!/usr/bin/env python3
"""Host Linux: MPRIS + capa de fondo en Hyprland + RGB."""
import array, json, os, shutil, subprocess, threading, time
from ctypes import CDLL
CDLL("libgtk4-layer-shell.so")  # debe cargarse antes que GTK
import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Gtk4LayerShell", "1.0")
gi.require_version("WebKit", "6.0")
from gi.repository import Gtk, GLib, WebKit, Gtk4LayerShell as Shell
import core

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = {"rgb": True, "hide_when_busy": True, "offset": 0.0}
try:
    CFG.update(json.load(open(os.path.expanduser("~/.config/lyricwall.json"))))
except (OSError, ValueError):
    pass
SEP = "\x1f"
FIELDS = ["playerName", "status", "title", "artist", "album",
          "mpris:length", "mpris:artUrl", "position"]

def run(*cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=3).stdout
    except Exception:
        return ""

def player():
    out = run("playerctl", "-a", "metadata", "--format",
              SEP.join("{{%s}}" % f for f in FIELDS))
    rows = [dict(zip(FIELDS, l.split(SEP))) for l in out.splitlines() if l.count(SEP) == 7]
    rows = [r for r in rows if r["status"] == "Playing" and r["title"]]
    rows.sort(key=lambda r: not any(n in r["playerName"].lower() for n in ("spotify", "tidal")))
    return rows[0] if rows else None

def busy_monitors():
    try:
        ws = {w["id"]: w["windows"] for w in json.loads(run("hyprctl", "workspaces", "-j"))}
        return {m["name"] for m in json.loads(run("hyprctl", "monitors", "-j"))
                if ws.get(m["activeWorkspace"]["id"], 0) > 0}
    except Exception:
        return set()

color = (255, 255, 255)

def set_rgb(h):
    global color
    color = tuple(int(h[i:i+2], 16) for i in (1, 3, 5))

def js_all(code):
    for _, win, web in windows:
        if win.get_visible():
            web.evaluate_javascript(code, -1, None, None, None, None)

def beats():
    """Escucha la salida de audio: cada golpe de bajo mueve pantalla y RGB."""
    rgb = CFG["rgb"] and shutil.which("openrgb")
    if rgb:
        from openrgb import OpenRGBClient
        from openrgb.utils import RGBColor
        subprocess.Popen(["openrgb", "--server"], stdout=subprocess.DEVNULL)
    rec = subprocess.Popen(["parec", "-d", "@DEFAULT_MONITOR@", "--format=s16le", "--rate=11025",
                            "--channels=1", "--latency-msec=30"], stdout=subprocess.PIPE)
    client, retry, low, avg, level, last = None, time.time() + 3, 0.0, 0.0, 0.0, 0.0
    while True:
        data = rec.stdout.read(1024)
        if len(data) < 1024:
            print("audio: parec se detuvo", flush=True)
            return
        e = 0.0
        for v in array.array("h", data):
            low += (v - low) * .1
            e += abs(low)
        e /= 512
        now = time.time()
        level *= .82
        if e > avg * 1.35 and e > 200 and now - last > .22:
            level, last = 1.0, now
            GLib.idle_add(js_all, "window.beat && beat()")
        avg = avg * .95 + e * .05
        if not rgb or now < retry:
            continue
        try:
            if client is None:
                client = OpenRGBClient()
                for d in client.devices:
                    try:
                        d.set_mode("direct")
                    except Exception as ex:
                        print("rgb", d.name, ex, flush=True)
                print("rgb:", [d.name for d in client.devices], flush=True)
            k = .2 + .8 * level
            client.set_color(RGBColor(*(int(c * k) for c in color)), fast=True)
        except Exception as ex:
            print("rgb:", ex, flush=True)
            client, retry = None, now + 5

windows = []

def push(state, busy):
    js = "window.update && update(%s)" % json.dumps(state)
    for name, win, web in windows:
        show = state is not None and not (CFG["hide_when_busy"] and name in busy)
        win.set_visible(show)
        if show:
            web.evaluate_javascript(js, -1, None, None, None, None)

def loop():
    key, song = None, {}
    while True:
        p = player()
        state = None
        if p:
            k = (p["title"], p["artist"])
            if k != key:
                key = k
                secs = int(p["mpris:length"] or 0) / 1e6
                colors, art = core.cover(p["mpris:artUrl"])
                song = {"id": "|".join(k), "title": p["title"], "artist": p["artist"],
                        "colors": colors, "cover": art,
                        "lines": core.lyrics(p["title"], p["artist"], p["album"], secs)}
                set_rgb(song["colors"][2])
                p = player() or p  # posición fresca tras descargar
            state = dict(song, pos=int(p["position"] or 0) / 1e6 + CFG["offset"])
        GLib.idle_add(push, state, busy_monitors())
        time.sleep(.5)

def activate(app):
    html = open(os.path.join(HERE, "ui.html"), encoding="utf-8").read()
    monitors = Gtk.Widget.get_display(Gtk.Window()).get_monitors()
    for mon in monitors:
        win = Gtk.Window(application=app)
        Shell.init_for_window(win)
        Shell.set_namespace(win, "lyricwall")
        Shell.set_monitor(win, mon)
        Shell.set_layer(win, Shell.Layer.BOTTOM)
        Shell.set_exclusive_zone(win, -1)
        for edge in (Shell.Edge.TOP, Shell.Edge.BOTTOM, Shell.Edge.LEFT, Shell.Edge.RIGHT):
            Shell.set_anchor(win, edge, True)
        web = WebKit.WebView()
        web.load_html(html, "https://lyricwall.local/")
        win.set_child(web)
        windows.append((mon.get_connector(), win, web))
    app.hold()
    threading.Thread(target=beats, daemon=True).start()
    threading.Thread(target=loop, daemon=True).start()

app = Gtk.Application(application_id="dev.lyricwall")
app.connect("activate", activate)
app.run()
