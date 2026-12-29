#!/usr/bin/env bash
set -e
cd "$(dirname "$(readlink -f "$0")")"
sudo pacman -S --needed python python-gobject python-pillow gtk4 gtk4-layer-shell webkitgtk-6.0 playerctl git github-cli libpulse libnotify
command -v asusctl >/dev/null || sudo pacman -S --needed asusctl
sudo systemctl start asusd || true
[ -d .venv ] || /usr/bin/python3 -m venv --system-site-packages .venv
echo 'SUBSYSTEM=="hidraw", ATTRS{idVendor}=="3151", ATTRS{idProduct}=="502d", KERNELS=="*:1.2", TAG+="uaccess"' | sudo tee /etc/udev/rules.d/70-lyricwall-x68.rules >/dev/null
sudo udevadm control --reload-rules && sudo udevadm trigger
mkdir -p ~/.config/systemd/user
cat > ~/.config/systemd/user/lyricwall.service <<UNIT
[Unit]
Description=Lyricwall
PartOf=graphical-session.target
After=graphical-session.target
[Service]
ExecStart=$PWD/.venv/bin/python $PWD/lyricwall.py
Restart=on-failure
ExecStopPost=$PWD/.venv/bin/python $PWD/rgb.py restore
UNIT
systemctl --user daemon-reload
# ya no arranca solo: se prende y apaga a mano
systemctl --user disable lyricwall 2>/dev/null || true
rm -f ~/.config/systemd/user/graphical-session.target.wants/lyricwall.service
systemctl --user stop lyricwall
mkdir -p ~/.local/bin ~/.local/share/applications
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
B=~/.config/hypr/bindings.lua
if [ -f "$B" ] && ! grep -q lyricwall-toggle "$B"; then
  printf '\no.bind("SUPER + ALT + L", "Lyricwall", "%s")\n' "$HOME/.local/bin/lyricwall-toggle" >> "$B"
  hyprctl reload && hyprctl configerrors
fi

[ -d .git ] || git init -b main
printf '__pycache__/\n.venv/\n' > .gitignore
git add -A
git diff --cached --quiet || git commit -m "lyricwall: actualización"
if git remote get-url origin >/dev/null 2>&1; then
  git push -u origin HEAD
else
  gh auth status >/dev/null 2>&1 || gh auth login
  gh repo create lyricwall --private --source=. --push
fi
echo "Listo. Super+Alt+L prende y apaga lyricwall."
