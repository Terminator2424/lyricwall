#!/usr/bin/env bash
# Instala lyricwall en Arch/Omarchy con Hyprland.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
command -v pacman >/dev/null || { echo "Solo Arch y derivadas."; exit 1; }
sudo pacman -S --needed python python-gobject python-pillow gtk4 gtk4-layer-shell webkitgtk-6.0 playerctl libpulse libnotify

# RGB opcional, solo si el equipo tiene el hardware
if grep -qi asus /sys/class/dmi/id/sys_vendor; then
  command -v asusctl >/dev/null || sudo pacman -S --needed asusctl || echo "Sin asusctl: teclado ASUS desactivado."
  sudo systemctl start asusd || true
fi
echo 'SUBSYSTEM=="hidraw", DEVPATH=="*:1.2/0003:3151:502D.*", TAG+="uaccess"' | sudo tee /etc/udev/rules.d/70-lyricwall-x68.rules >/dev/null
sudo udevadm control --reload-rules
sudo udevadm trigger --subsystem-match=hidraw

mkdir -p ~/.config/systemd/user ~/.local/bin ~/.local/share/applications
cat > ~/.config/systemd/user/lyricwall.service <<UNIT
[Unit]
Description=Lyricwall
PartOf=graphical-session.target
After=graphical-session.target
[Service]
ExecStart=/usr/bin/python3 "$PWD/lyricwall.py"
ExecStopPost=/usr/bin/python3 "$PWD/rgb.py" restore
Restart=on-failure
UNIT
cat > ~/.local/bin/lyricwall-toggle <<'T'
#!/bin/sh
if systemctl --user is-active --quiet lyricwall; then
  systemctl --user stop lyricwall; notify-send "Lyricwall apagado"
else
  systemctl --user start lyricwall; notify-send "Lyricwall encendido"
fi
T
chmod +x ~/.local/bin/lyricwall-toggle
printf '[Desktop Entry]\nType=Application\nName=Lyricwall\nExec=%s\nIcon=multimedia-audio-player\nTerminal=false\n' "$HOME/.local/bin/lyricwall-toggle" > ~/.local/share/applications/lyricwall.desktop

systemctl --user daemon-reload
systemctl --user stop lyricwall

B=~/.config/hypr/bindings.lua
if [[ -f "$B" ]] && ! grep -q lyricwall-toggle "$B"; then
  printf '\no.bind("SUPER + ALT + L", "Lyricwall", "%s")\n' "$HOME/.local/bin/lyricwall-toggle" >> "$B"
  hyprctl reload || true
fi
echo "Instalado. Super+Alt+L enciende y apaga lyricwall."
