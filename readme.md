# LyriCLI 🎵

> Karaoke sincronizado directamente en tu terminal. Detecta la canción que estás escuchando, busca las letras y las muestra en tiempo real. Automático.

```
╔══════════════════════════════════════════════════════╗
║          LYRICLI  //  terminal karaoke               ║
║          Detecta tu canción → busca LRC → sincroniza ║
╚══════════════════════════════════════════════════════╝
```

---

## ¿Qué hace?

LyriCLI detecta automáticamente la canción que está sonando en tu computadora, consulta la API de [lrclib.net](https://lrclib.net) para obtener las letras en formato LRC y las sincroniza en tiempo real dentro de tu terminal con colores neón y efecto glitch al cambiar de línea.

- Detección automática vía **Windows Media Session** o **MPRIS** en Linux
- Letras sincronizadas con timestamps precisos (formato LRC)
- Renderizado con **Rich** — tipografía grande, colores, progreso
- Efecto glitch al cambiar de línea
- Cambia de canción sin reiniciar nada
- Modo manual si el reproductor no se detecta

---

## Requisitos

- Python 3.8+
- Node.js (para el banner con `cfonts`)

---

## Instalación

### 1. Clona el repositorio

```bash
git clone https://github.com/TU_USUARIO/lyricli.git
cd lyricli
```

### 2. Instala las dependencias base

```bash
pip install requests rich
```

### 3. Instala las dependencias según tu sistema operativo

**Windows**
```bash
pip install winrt-Windows.Media.Control
pip install winrt-Windows.Foundation winrt-Windows.Foundation.Collections
```

**Linux**
```bash
pip install dbus-python mutagen
```

### 4. Instala las dependencias de Node

```bash
npm install
```

---

## Uso

**Auto-detección** — detecta automáticamente lo que está sonando:
```bash
python lyrics.py
```

**Modo manual** — ingresa el artista y canción:
```bash
python lyrics.py --manual
```

**Pasando artista y título directamente:**
```bash
python lyrics.py --artist "Radiohead" --title "Creep"
```

**Modo simulación** — prueba sin reproductor real:
```bash
python lyrics.py --simulate
```

---

## Opciones

| Flag | Descripción | Default |
|---|---|---|
| `--manual` | Entrada manual de artista y canción | — |
| `--simulate` | Simula reproducción con Radiohead - Creep | — |
| `--artist` | Nombre del artista | — |
| `--title` | Título de la canción | — |
| `--album` | Álbum (opcional, mejora la búsqueda) | — |
| `--offset` | Ajuste de sincronización en segundos | `0.35` |
| `--font` | Tipografía del karaoke | `small` |
| `--list-fonts` | Muestra las tipografías disponibles | — |
| `--color-follow` | Activa seguimiento de letra en verde | — |
| `--fill-ratio` | Porcentaje del intervalo para rellenar cada línea | `0.75` |
| `--line-preroll` | Segundos antes para mostrar la siguiente línea | `0.35` |

---

## Tipografías disponibles

```bash
python lyrics.py --list-fonts
```

Opciones: `normal`, `small`, `standard`, `big`, `slant`, `smslant`, `straight`, `doom`, `rounded`, `roman`, `univers`, `colossal`, `ansi_regular`, `ansi_shadow`

Ejemplo:
```bash
python lyrics.py --font doom
```

---

## Compatibilidad

| Sistema | Reproductor | Estado |
|---|---|---|
| Windows | Spotify, navegadores, Windows Media Player | ✅ |
| Linux | Spotify, VLC, Rhythmbox, MPD, ncspot (MPRIS) | ✅ |
| macOS | — | ❌ No soportado |

---

## Dependencias

| Paquete | Uso |
|---|---|
| `requests` | Consultas a la API de lrclib.net |
| `rich` | Renderizado en terminal |
| `pyfiglet` | Tipografía ASCII grande (opcional) |
| `cfonts` | Banner del título (Node.js) |
| `winrt` / `winsdk` | Detección de reproductor en Windows |
| `dbus-python` | Detección de reproductor en Linux (MPRIS) |

---

## Créditos

Letras obtenidas desde [lrclib.net](https://lrclib.net) — API pública y gratuita de letras sincronizadas.

---

## Licencia

MIT