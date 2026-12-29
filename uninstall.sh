#!/usr/bin/env bash
# Quita lo que creó install.sh. No desinstala paquetes ni borra esta carpeta.
systemctl --user stop lyricwall 2>/dev/null
rm -f ~/.config/systemd/user/lyricwall.service ~/.local/bin/lyricwall-toggle ~/.local/share/applications/lyricwall.desktop
[[ -f ~/.config/hypr/bindings.lua ]] && sed -i '/lyricwall-toggle/d' ~/.config/hypr/bindings.lua
sudo rm -f /etc/udev/rules.d/70-lyricwall-x68.rules
systemctl --user daemon-reload
echo "Lyricwall desinstalado."
