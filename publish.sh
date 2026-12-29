#!/usr/bin/env bash
# Para el autor: commit, push, descripción y temas. No cambia la visibilidad.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
rm -rf .venv toggle.sh
gh auth status 2>&1 | grep -q "workflow" || gh auth refresh -h github.com -s workflow
sed -i "s|<URL-de-este-repositorio>|$(gh repo view --json url -q .url)|" README.md
git add -A
git diff --cached --quiet || git commit -m "Pruebas, documentación, instalador y CI"
git push -u origin HEAD
gh repo edit --description "Letras animadas en el escritorio para Hyprland, con colores de la portada y RGB al ritmo" \
  --add-topic linux --add-topic hyprland --add-topic omarchy --add-topic lyrics --add-topic mpris \
  --add-topic spotify --add-topic tidal --add-topic rgb --add-topic python --add-topic kinetic-typography
