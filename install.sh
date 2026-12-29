#!/usr/bin/env bash
set -e
cd "$(dirname "$(readlink -f "$0")")"
sudo pacman -S --needed python python-gobject python-pillow gtk4 gtk4-layer-shell webkitgtk-6.0 playerctl openrgb git github-cli
# acceso RGB a placa base y RAM
echo i2c-dev | sudo tee /etc/modules-load.d/i2c-dev.conf >/dev/null
sudo modprobe i2c-dev || true

mkdir -p ~/.config/systemd/user
cat > ~/.config/systemd/user/lyricwall.service <<UNIT
[Unit]
Description=Lyricwall
PartOf=graphical-session.target
After=graphical-session.target
[Service]
ExecStart=/usr/bin/python3 $PWD/lyricwall.py
Restart=on-failure
[Install]
WantedBy=graphical-session.target
UNIT
systemctl --user daemon-reload
systemctl --user enable lyricwall
systemctl --user restart lyricwall

[ -d .git ] || git init -b main
printf '__pycache__/\n' > .gitignore
git add -A
git diff --cached --quiet || git commit -m "lyricwall: actualización"
if git remote get-url origin >/dev/null 2>&1; then
  git push -u origin HEAD
else
  gh auth status >/dev/null 2>&1 || gh auth login
  gh repo create lyricwall --private --source=. --push
fi
echo "Listo. Pon una canción y deja un workspace vacío."
