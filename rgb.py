"""RGB: teclado ASUS (asusctl) y Attack Shark X68HE (hidraw)."""
import fcntl, glob, json, os, shutil, subprocess, sys, threading, time

SET, GET = 0xC0414806, 0xC0414807  # HIDIOC[SG]FEATURE(65)
SAVED = os.path.expanduser("~/.cache/lyricwall-x68.json")
CONFIG = os.path.expanduser("~/.config/lyricwall.json")

def packet(data, size):
    """size=7 o 8: cuántos bytes suma el checksum."""
    p = (list(data) + [0] * size)[:size]
    return bytes(p + [0xFF - (sum(p) & 0xFF)]).ljust(64, b"\0")

class X68:
    def __init__(self):
        self.fd, self.live = None, False

    def open(self):
        for u in glob.glob("/sys/class/hidraw/*/device/uevent"):
            t = open(u).read().upper()
            if "00003151:0000502D" in t and "/INPUT2\n" in t:
                self.fd = os.open("/dev/" + u.split("/")[4], os.O_RDWR)
                ident = int.from_bytes(self.read(0x8F)[1:5], "little")
                if ident not in (2270, 2472, 2902):
                    raise OSError("revisión no soportada: %d" % ident)
                return
        raise OSError("X68HE no conectado por cable")

    def send(self, p):
        fcntl.ioctl(self.fd, SET, b"\0" + p)

    def read(self, cmd):
        self.send(packet([cmd], 7))
        time.sleep(.03)
        buf = bytearray(65)
        fcntl.ioctl(self.fd, GET, buf)
        if buf[1] != cmd:
            raise OSError("respuesta inesperada")
        return bytes(buf[1:])

    def color(self, rgb):
        if self.fd is None:
            self.open()
        if not self.live:
            state = self.read(0x87)
            if state[1] != 21:  # guarda tu luz normal
                json.dump(list(state[1:8]), open(SAVED, "w"))
            self.send(packet([0x07, 21, 4, 4, 0, 250, 255, 250], 8))
            self.live = True
        self.send(packet([0x0E, *rgb], 7))

    def restore(self):
        if not os.path.exists(SAVED):
            return
        if self.fd is None:
            self.open()
        self.send(packet([0x07] + json.load(open(SAVED)), 8))
        os.remove(SAVED)
        self.live = False

class Asus:
    def color(self, rgb):
        subprocess.run(["asusctl", "aura", "effect", "static", "-c", "%02x%02x%02x" % tuple(rgb)],
                       check=True, capture_output=True, timeout=5)

    def restore(self):
        try:
            normal = json.load(open(CONFIG)).get("laptop_normal")
        except (OSError, ValueError):
            normal = None
        if not normal and shutil.which("omarchy-theme-set-keyboard"):
            subprocess.run(["omarchy-theme-set-keyboard"], timeout=10)
        else:
            h = (normal or "ffffff").lstrip("#")
            self.color(bytes.fromhex(h))

def worker(dev, flash, active, color):
    owned, level, shown, idle = False, .25, None, time.time()
    while True:
        hit = flash.wait(.1)
        time.sleep(.02)
        try:
            if active.is_set():
                idle = time.time()
                if isinstance(dev, Asus):  # asusctl es lento: solo dos niveles
                    level = 1.0 if hit else .3
                else:
                    level = 1.0 if hit else max(.2, level * .65)
                c = [int(v * level) for v in color()]
                if c != shown:
                    dev.color(c)
                    shown, owned = c, True
            elif owned and time.time() - idle > 1.5:
                dev.restore()
                owned, shown = False, None
        except Exception as e:
            print("rgb", type(dev).__name__, e, flush=True)
            time.sleep(5)
        if hit:
            time.sleep(.08)
            flash.clear()

def start(flashes, active, color):
    for dev, flash in zip((Asus(), X68()), flashes):
        threading.Thread(target=worker, args=(dev, flash, active, color), daemon=True).start()

if __name__ == "__main__":
    for dev in (Asus(), X68()):
        try:
            if "test" in sys.argv:
                for c in ((255, 0, 0), (0, 255, 0), (0, 0, 255)):
                    dev.color(c)
                    time.sleep(1.5)
            dev.restore()
            print(type(dev).__name__, "OK")
        except Exception as e:
            print(type(dev).__name__, "ERROR:", e)
