# LyriCLI

Karaoke sincronizado directamente en tu terminal. LyriCLI detecta la cancion que estas escuchando, busca letras sincronizadas en formato LRC y las muestra en tiempo real.

```text
  _               _      _ _
 | |    _   _ _ _(_) ___| (_)
 | |   | | | | '__| |/ __| | |
 | |___| |_| | |  | | (__| | |
 |_____|\__, |_|  |_|\___|_|_|
        |___/
          L Y R I C L I  //  lyrics sync
```

## Que Hace

- Detecta automaticamente lo que suena en Spotify, navegadores u otros reproductores compatibles.
- Busca letras sincronizadas usando [lrclib.net](https://lrclib.net).
- Muestra la letra en pantalla completa dentro de la terminal.
- Cambia la letra automaticamente cuando cambia la cancion.
- Incluye modo manual y modo simulacion para probar sin reproductor.

## Requisitos

Antes de instalar LyriCLI necesitas:

- Python 3.8 o superior.
- Git, si quieres clonar el repositorio desde GitHub.
- Windows Terminal recomendado si usas Windows.
- Conexion a internet para descargar dependencias y buscar letras.

No necesitas Node.js ni npm.

## Instalacion En Windows

### 1. Instala Python

Descarga Python desde:

[https://www.python.org/downloads/](https://www.python.org/downloads/)

Durante la instalacion, activa la casilla:

```text
Add Python to PATH
```

Despues abre PowerShell y comprueba que Python quedo instalado:

```powershell
python --version
pip --version
```

Si alguno de esos comandos no funciona, cierra y vuelve a abrir PowerShell. Si sigue sin funcionar, probablemente Python no fue agregado al PATH.

### 2. Descarga El Proyecto

Si tienes Git instalado, usa:

```powershell
git clone https://github.com/Gmsus4/lyricli.git
cd lyricli
```

Si no tienes Git, tambien puedes descargar el proyecto como ZIP desde GitHub:

1. Entra al repositorio en GitHub.
2. Presiona `Code`.
3. Presiona `Download ZIP`.
4. Extrae el ZIP.
5. Abre PowerShell dentro de la carpeta extraida.

### 3. Instala Las Dependencias

Abre PowerShell dentro de la carpeta del proyecto.

Si descargaste con Git, ya deberias estar dentro porque antes escribiste:

```powershell
cd lyricli
```

Si descargaste el ZIP, entra a la carpeta extraida, haz clic derecho en un espacio vacio y elige `Abrir en Terminal` o `Abrir PowerShell aqui`.

Cuando PowerShell este abierto dentro de la carpeta donde esta `lyrics.py`, pega estos comandos y presiona Enter:

```powershell
pip install requests rich pyfiglet
pip install winrt-Windows.Media.Control
pip install winrt-Windows.Foundation winrt-Windows.Foundation.Collections
```

Estas dependencias permiten:

- `requests`: buscar letras en internet.
- `rich`: dibujar la interfaz en la terminal.
- `pyfiglet`: mostrar letras grandes tipo ASCII.
- `winrt-*`: detectar la cancion que se reproduce en Windows.

### 4. Ejecuta LyriCLI

En esa misma ventana de PowerShell, con Spotify o algun reproductor abierto, pega este comando y presiona Enter:

```powershell
python lyrics.py
```

Si todo esta bien, LyriCLI detectara la cancion actual y buscara la letra.

## Instalacion En Linux

### 1. Instala Python, pip y Git

En Ubuntu/Debian:

```bash
sudo apt update
sudo apt install python3 python3-pip git
```

### 2. Descarga El Proyecto

```bash
git clone https://github.com/Gmsus4/lyricli.git
cd lyricli
```

### 3. Instala Dependencias

En la terminal, dentro de la carpeta `lyricli`, pega estos comandos y presiona Enter:

```bash
pip install requests rich pyfiglet
pip install dbus-python mutagen
```

En Linux, la deteccion de reproductores usa MPRIS. Funciona con reproductores como Spotify, VLC, Rhythmbox, MPD y ncspot si exponen metadata por MPRIS.

### 4. Ejecuta

En esa misma terminal, dentro de la carpeta `lyricli`, ejecuta:

```bash
python3 lyrics.py
```

## Uso Basico

Detectar automaticamente lo que esta sonando:

```bash
python lyrics.py
```

En Linux puede que necesites usar:

```bash
python3 lyrics.py
```

Modo manual, para escribir artista y cancion:

```bash
python lyrics.py --manual
```

Pasar artista y titulo directamente:

```bash
python lyrics.py --artist "Radiohead" --title "Creep"
```

Modo simulacion, util para comprobar que la interfaz funciona:

```bash
python lyrics.py --simulate
```

Ver tipografias disponibles:

```bash
python lyrics.py --list-fonts
```

Elegir otra tipografia:

```bash
python lyrics.py --font doom
```

## Opciones

| Opcion | Descripcion | Default |
|---|---|---|
| `--manual` | Pide artista y cancion manualmente | Desactivado |
| `--simulate` | Simula una cancion de prueba | Desactivado |
| `--artist` | Nombre del artista | Vacio |
| `--title` | Nombre de la cancion | Vacio |
| `--album` | Album, opcional para mejorar la busqueda | Vacio |
| `--offset` | Ajuste de sincronizacion en segundos | `0.35` |
| `--font` | Tipografia del karaoke | `ansi_regular` |
| `--list-fonts` | Muestra tipografias disponibles | Desactivado |
| `--color-follow` | Activa seguimiento verde de la letra | Activado |
| `--fill-ratio` | Porcentaje usado para rellenar cada linea | `0.75` |
| `--line-preroll` | Muestra la siguiente linea un poco antes | `0.35` |

Tipografias disponibles:

```text
normal, small, standard, big, slant, smslant, straight, doom,
rounded, roman, univers, colossal, ansi_regular, ansi_shadow
```

## Compatibilidad

| Sistema | Reproductores | Estado |
|---|---|---|
| Windows | Spotify, navegadores, Windows Media Player y apps compatibles con Windows Media Session | Soportado |
| Linux | Spotify, VLC, Rhythmbox, MPD, ncspot y reproductores compatibles con MPRIS | Soportado |
| macOS | No implementado | No soportado |

## Problemas Comunes

### `python` no se reconoce como comando

Python no esta agregado al PATH. Reinstala Python y marca `Add Python to PATH`, o prueba:

```powershell
py lyrics.py
```

### No detecta Spotify o la cancion actual

En Windows, verifica que instalaste:

```powershell
pip install winrt-Windows.Media.Control
pip install winrt-Windows.Foundation winrt-Windows.Foundation.Collections
```

Tambien intenta pausar y reproducir de nuevo la cancion, o cambiar de cancion para que Windows actualice la metadata.

### No encuentra letra

LyriCLI depende de que la cancion exista en lrclib.net. Puedes probar en modo manual:

```powershell
python lyrics.py --artist "Nombre del artista" --title "Nombre de la cancion"
```

### La terminal se ve rara

Usa Windows Terminal y ponla en pantalla completa. Algunas consolas antiguas no dibujan bien caracteres grandes o colores.

## Dependencias

| Paquete | Uso |
|---|---|
| `requests` | Consultas a lrclib.net |
| `rich` | Interfaz y colores en terminal |
| `pyfiglet` | Tipografia ASCII grande |
| `winrt-Windows.*` | Deteccion de reproductor en Windows |
| `dbus-python` | Deteccion de reproductor en Linux |
| `mutagen` | Utilidades de metadata en Linux |

## Creditos

Letras obtenidas desde [lrclib.net](https://lrclib.net), una API publica de letras sincronizadas.

## Licencia

MIT
