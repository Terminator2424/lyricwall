# lyricwall

Letras animadas en el escritorio para Hyprland. Toma los colores de la portada, muestra la carátula en los instrumentales y mueve el RGB con el bajo.

![Vista de lyricwall](docs/captura.jpg)

## Funciones

- Cualquier reproductor con MPRIS; prioriza Spotify y TIDAL.
- Tipografía animada con ojo de pez, escenas variables y tratamiento especial para los coros.
- Se oculta al pausar o cuando hay ventanas en el monitor.
- Apagado no deja procesos en memoria.

## Requisitos

Arch Linux u Omarchy 4 con Hyprland. El instalador usa pacman.

## Instalación

```bash
git clone https://github.com/Terminator2424/lyricwall lyricwall
cd lyricwall
./install.sh
```

No mueva la carpeta después de instalar; si la mueve, ejecute de nuevo `install.sh`. Para quitarlo: `./uninstall.sh`.

## Uso

`Super + Alt + L` enciende y apaga. También aparece como "Lyricwall" en el lanzador.

Configuración opcional en `~/.config/lyricwall.json`:

| Clave | Predeterminado | Efecto |
| --- | --- | --- |
| `rgb` | `true` | Controla los teclados |
| `hide_when_busy` | `true` | Oculta la letra si hay ventanas |
| `offset` | `0.0` | Segundos para adelantar la letra |
| `laptop_normal` | tema de Omarchy o blanco | Color al que vuelve el portátil |

## Hardware RGB probado

- ASUS ROG Strix G16 G614JV, mediante `asusctl`.
- Attack Shark X68HE por cable (`3151:502d`). Solo escribe en revisiones conocidas.

## Privacidad y permisos

Envía título, artista, álbum y duración a [LRCLIB](https://lrclib.net), carga fuentes de Google Fonts y descarga la portada desde la dirección que entrega el reproductor. El audio se analiza en memoria y no se guarda ni se envía. La regla udev da acceso únicamente a la interfaz de control del X68HE.

## Límites

La sincronía es por línea; el ritmo por palabra es estimado. No todas las canciones tienen letra sincronizada. No hay versión para Windows.

## Desarrollo

```bash
pip install --only-binary :all: --require-hashes -r requirements-dev.txt
playwright install chromium
pytest
```

## Créditos

Letras: LRCLIB. Protocolo del X68HE documentado por [diogor0d/attack-shark-api](https://github.com/diogor0d/attack-shark-api).

Licencia MIT.
