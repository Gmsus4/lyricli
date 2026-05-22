#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════╗
║          LYRICS SYNC  //  terminal karaoke           ║
║          Detecta tu canción → busca LRC → sincroniza ║
╚══════════════════════════════════════════════════════╝

Uso:
    python3 lyrics_sync.py              # auto-detecta Windows/MPRIS
    python3 lyrics_sync.py --manual     # entrada manual de artista/canción

Requiere:
    pip install requests rich
    pip install winrt-Windows.Media.Control  # Windows
    pip install winrt-Windows.Foundation winrt-Windows.Foundation.Collections  # Windows
    pip install dbus-python mutagen    # Linux/MPRIS
"""

import sys
import time
import re
import threading
import argparse
import os
import signal
import asyncio
import platform
import subprocess
from functools import lru_cache
from typing import Optional

import requests
from rich.console import Console
from rich.text import Text
from rich.panel import Panel
from rich.console import Group
from rich.align import Align
from rich.live import Live
from rich.style import Style
from rich.columns import Columns
from rich import box

try:
    from pyfiglet import Figlet
    KARAOKE_FONT = Figlet(font="small", width=220)
except ImportError:
    Figlet = None
    KARAOKE_FONT = None

FONT_PRESETS = {
    "normal": None,
    "small": "small",
    "standard": "standard",
    "big": "big",
    "slant": "slant",
    "smslant": "smslant",
    "straight": "straight",
    "doom": "doom",
    "rounded": "rounded",
    "roman": "roman",
    "univers": "univers",
    "colossal": "colossal",
    "ansi_regular": "ansi_regular",
    "ansi_shadow": "ansi_shadow",
}


def set_karaoke_font(font_name: str) -> None:
    """Selecciona la tipografia del karaoke."""
    global KARAOKE_FONT
    figlet_name = FONT_PRESETS.get(font_name)
    if not figlet_name or Figlet is None:
        KARAOKE_FONT = None
        return
    try:
        KARAOKE_FONT = Figlet(font=figlet_name, width=240)
    except Exception:
        KARAOKE_FONT = Figlet(font="small", width=220)


def print_font_presets() -> None:
    console.print(f"\n[bold {C_CYAN}]Tipografias disponibles[/]\n")
    for name in FONT_PRESETS:
        console.print(f"  [{C_GOLD}]{name}[/]")
    console.print(f"\n[{C_DIM}]Ejemplo:[/] python lyrics.py --font rounded\n")

PIXEL_FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "J": ("00111", "00010", "00010", "00010", "10010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "01010", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "01010", "00100", "00100", "00100", "01010", "10001"),
    "Y": ("10001", "01010", "00100", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "10000", "11110", "00001", "00001", "11110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    ".": ("00000", "00000", "00000", "00000", "00000", "00110", "00110"),
    ",": ("00000", "00000", "00000", "00000", "00110", "00100", "01000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    ":": ("00000", "00110", "00110", "00000", "00110", "00110", "00000"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}

# ─────────────────────────────────────────────
#  Intentar importar dbus (solo Linux con MPRIS)
# ─────────────────────────────────────────────
try:
    import dbus
    DBUS_AVAILABLE = True
except ImportError:
    DBUS_AVAILABLE = False

# Windows: sesiones multimedia del sistema (Spotify, navegador, etc.)
try:
    from winrt.windows.media.control import (
        GlobalSystemMediaTransportControlsSessionManager as MediaManager,
        GlobalSystemMediaTransportControlsSessionPlaybackStatus as WinPlaybackStatus,
    )
    WINRT_AVAILABLE = True
except ImportError:
    try:
        from winsdk.windows.media.control import (
            GlobalSystemMediaTransportControlsSessionManager as MediaManager,
            GlobalSystemMediaTransportControlsSessionPlaybackStatus as WinPlaybackStatus,
        )
        WINRT_AVAILABLE = True
    except ImportError:
        WINRT_AVAILABLE = False

console = Console()

# ═══════════════════════════════════════════════
#  PALETA HACKER FRIKI
# ═══════════════════════════════════════════════
C_PRIMARY   = "#00FF41"   # verde matrix
C_DIM       = "#006B1B"   # verde oscuro
C_ACCENT    = "#39FF14"   # neon lime
C_CYAN      = "#00FFFF"   # cian eléctrico
C_GOLD      = "#FFD700"   # dorado
C_GRAY      = "#3A3A3A"   # gris apagado
C_WHITE     = "#E0E0E0"   # blanco suave
C_RED       = "#FF003C"   # rojo error
C_PURPLE    = "#BF00FF"   # púrpura neón
C_ORANGE    = "#FF6600"   # naranja

IDLE_FRAMES = [
    [
        r"        ♪     ",
        r"    /\_/\     ",
        r"   ( o.o )    ",
        r"  <)  )╯      ",
        r"   /  \       ",
        r"  /_/\_\      ",
    ],
    [
        r"   ♫          ",
        r"    /\_/\     ",
        r"   ( ^.^ )    ",
        r"   ╰(  (╮     ",
        r"     \  \     ",
        r"     /_/\_\   ",
    ],
    [
        r"        ♫     ",
        r"    /\_/\     ",
        r"   ( -.- )    ",
        r"  ╭)  )>      ",
        r"     /  \     ",
        r"   _/_/\_\    ",
    ],
    [
        r"   ♪     ♫    ",
        r"    /\_/\     ",
        r"   ( >.< )    ",
        r"  ╰(  )╯      ",
        r"    /  \      ",
        r"   /_/\_\     ",
    ],
]


def load_instrumental_frames() -> list[list[str]]:
    """Carga frames ASCII externos si existen."""
    return IDLE_FRAMES
    base_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(base_dir, "instrumental_ascii.txt"),
        os.path.join(base_dir, "instrumental_ascii.txt.txt"),
    ]
    for path in candidates:
        if not os.path.exists(path):
            continue
        try:
            text = open(path, encoding="utf-8", errors="replace").read()
            frames: list[list[str]] = []
            current: list[str] = []
            for raw_line in text.splitlines():
                if re.match(r"^\s*---\s*Frame\s+\d+\s*---\s*$", raw_line, re.I):
                    if current:
                        frames.append(trim_ascii_frame(current))
                        current = []
                    continue
                current.append(raw_line.rstrip("\n"))
            if current:
                frames.append(trim_ascii_frame(current))
            return [frame for frame in frames if frame]
        except Exception:
            pass
    return IDLE_FRAMES


def trim_ascii_frame(frame: list[str]) -> list[str]:
    """Recorta espacios vacios alrededor de un frame ASCII."""
    lines = [line.rstrip() for line in frame]
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    if not lines:
        return []
    min_indent = min((len(line) - len(line.lstrip(" ")) for line in lines if line.strip()), default=0)
    return [line[min_indent:] for line in lines]


def fit_ascii_frame(frame: list[str], max_width: int, max_height: int) -> list[str]:
    """Reduce un frame ASCII completo sin recortar la figura."""
    if not frame:
        return frame
    density = {
        " ": 0,
        "░": 1,
        "▒": 2,
        "▓": 3,
        "█": 4,
    }
    lines = frame[:]
    width = max((len(line) for line in lines), default=0)
    if width > max_width:
        col_step = max(1, int((width + max_width - 1) / max_width))
        lines = [line[::col_step].rstrip() for line in lines]
        width = max((len(line) for line in lines), default=0)

    while len(lines) > max_height:
        compressed = []
        for idx in range(0, len(lines), 2):
            upper = lines[idx]
            lower = lines[idx + 1] if idx + 1 < len(lines) else ""
            merged = []
            for col in range(max(len(upper), len(lower))):
                a = upper[col] if col < len(upper) else " "
                b = lower[col] if col < len(lower) else " "
                merged.append(a if density.get(a, 1) >= density.get(b, 1) else b)
            compressed.append("".join(merged).rstrip())
        lines = compressed

    return trim_ascii_frame(lines)

ANSI_PATTERN = re.compile(r"\x1b\[[0-9;]*m")
CFONTS_NODE_SCRIPT = """
const cfonts = require('cfonts');
const text = process.argv.slice(1).join(' ');
const out = cfonts.render(text, {
  font: 'slick',
  align: 'left',
  colors: ['white'],
  background: 'transparent',
  letterSpacing: 0,
  lineHeight: 0,
  space: false,
  gradient: false,
  env: 'node'
});
process.stdout.write(out.string);
"""


@lru_cache(maxsize=256)
def render_cfont(text: str) -> tuple[str, ...]:
    """Renderiza texto con cfonts y cachea el resultado para no trabar el loop."""
    if not text:
        return ("",)
    try:
        result = subprocess.run(
            ["node", "-e", CFONTS_NODE_SCRIPT, text],
            cwd=os.path.dirname(os.path.abspath(__file__)),
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=2,
        )
        if result.returncode == 0 and result.stdout.strip():
            cleaned = ANSI_PATTERN.sub("", result.stdout).rstrip("\n")
            lines = cleaned.splitlines()
            while lines and not lines[0].strip():
                lines.pop(0)
            while lines and not lines[-1].strip():
                lines.pop()
            return tuple(lines)
    except Exception:
        pass
    return (text.upper(),)


# ═══════════════════════════════════════════════
#  UTILIDADES DE TIEMPO
# ═══════════════════════════════════════════════

def ms_to_sec(ms: int) -> float:
    return ms / 1000.0


def format_time(seconds: float) -> str:
    m = int(seconds) // 60
    s = int(seconds) % 60
    return f"{m:02d}:{s:02d}"


# ═══════════════════════════════════════════════
#  DETECCIÓN MPRIS (D-Bus / Linux)
# ═══════════════════════════════════════════════

class MPRISPlayer:
    """Wrapper para reproductores de música vía D-Bus MPRIS2."""

    def __init__(self):
        self.player = None
        self.props_iface = None
        self._connect()

    def _connect(self) -> bool:
        if not DBUS_AVAILABLE:
            return False
        try:
            bus = dbus.SessionBus()
            players = [
                s for s in bus.list_names()
                if s.startswith("org.mpris.MediaPlayer2.")
            ]
            if not players:
                return False
            # Preferir Spotify, Rhythmbox, VLC, etc.
            priority = ["spotify", "rhythmbox", "vlc", "clementine",
                        "amarok", "audacious", "mpd", "ncspot"]
            chosen = players[0]
            for p in priority:
                for name in players:
                    if p in name.lower():
                        chosen = name
                        break

            obj = bus.get_object(chosen, "/org/mpris/MediaPlayer2")
            self.player = dbus.Interface(obj, "org.mpris.MediaPlayer2.Player")
            self.props_iface = dbus.Interface(obj, "org.freedesktop.DBus.Properties")
            return True
        except Exception:
            return False

    def get_metadata(self) -> Optional[dict]:
        if not self.props_iface:
            return None
        try:
            meta = self.props_iface.Get(
                "org.mpris.MediaPlayer2.Player", "Metadata"
            )
            title  = str(meta.get("xesam:title", ""))
            artist = str(meta.get("xesam:artist", [""])[0]) if meta.get("xesam:artist") else ""
            album  = str(meta.get("xesam:album", ""))
            length_us = int(meta.get("mpris:length", 0))  # microsegundos
            length_s  = length_us / 1_000_000
            return {"title": title, "artist": artist, "album": album, "duration": length_s}
        except Exception:
            return None

    def get_position(self) -> float:
        """Posición actual en segundos."""
        if not self.props_iface:
            return 0.0
        try:
            pos_us = int(self.props_iface.Get(
                "org.mpris.MediaPlayer2.Player", "Position"
            ))
            return pos_us / 1_000_000
        except Exception:
            return 0.0

    def is_playing(self) -> bool:
        if not self.props_iface:
            return False
        try:
            status = str(self.props_iface.Get(
                "org.mpris.MediaPlayer2.Player", "PlaybackStatus"
            ))
            return status == "Playing"
        except Exception:
            return False

    @property
    def available(self) -> bool:
        return self.props_iface is not None


class WindowsMediaPlayer:
    """Wrapper para la sesion multimedia activa en Windows."""

    def __init__(self):
        self.manager = None
        self.session = None
        self._position_base = 0.0
        self._position_checked_at = time.monotonic()
        self._cached_playing = False
        self._last_reported_position = 0.0
        self._connect()

    def _run_async(self, coro):
        async def _await_winrt(awaitable):
            return await awaitable

        try:
            return asyncio.run(_await_winrt(coro))
        except RuntimeError:
            loop = asyncio.new_event_loop()
            try:
                return loop.run_until_complete(_await_winrt(coro))
            finally:
                loop.close()

    def _connect(self) -> bool:
        if not WINRT_AVAILABLE:
            return False
        try:
            self.manager = self._run_async(MediaManager.request_async())
            self.session = self._choose_session()
            return self.session is not None
        except Exception:
            self.manager = None
            self.session = None
            return False

    def _get_sessions(self) -> list:
        if not self.manager:
            return []
        try:
            return list(self.manager.get_sessions())
        except Exception:
            return []

    def _choose_session(self):
        sessions = self._get_sessions()
        if not sessions:
            try:
                return self.manager.get_current_session()
            except Exception:
                return None

        def score(session) -> int:
            score_value = 0
            try:
                source = str(session.source_app_user_model_id or "").lower()
                playback = session.get_playback_info()
                if playback.playback_status == WinPlaybackStatus.PLAYING:
                    score_value += 100
                if "spotify" in source:
                    score_value += 20
                if "zunemusic" in source or "music" in source:
                    score_value += 10
                if any(browser in source for browser in ("chrome", "edge", "firefox", "brave")):
                    score_value += 5
            except Exception:
                pass
            return score_value

        return max(sessions, key=score)

    def _refresh_session(self) -> bool:
        if not self.manager and not self._connect():
            return False
        try:
            self.session = self._choose_session()
            return self.session is not None
        except Exception:
            return self._connect()

    def refresh_session(self) -> bool:
        """Reescanea sesiones. Es caro; usar solo para cambios de cancion."""
        return self._refresh_session()

    def _update_timeline_cache(self) -> None:
        if not self.session:
            self._cached_playing = False
            return
        try:
            previous_estimate = self.get_position()
            timeline = self.session.get_timeline_properties()
            playback = self.session.get_playback_info()
            reported_position = self._timespan_to_seconds(timeline.position)
            is_playing = playback.playback_status == WinPlaybackStatus.PLAYING

            # Windows puede reportar una posicion un poco vieja al refrescar metadata.
            # Evitamos saltos pequenos hacia atras porque hacen parpadear la letra.
            if is_playing and self._cached_playing:
                drift = reported_position - previous_estimate
                raw_delta = reported_position - self._last_reported_position
                if drift < 0 and raw_delta > -2.0:
                    reported_position = previous_estimate

            self._position_base = reported_position
            self._last_reported_position = self._timespan_to_seconds(timeline.position)
            self._position_checked_at = time.monotonic()
            self._cached_playing = is_playing
        except Exception:
            self._cached_playing = False

    @staticmethod
    def _timespan_to_seconds(value) -> float:
        if value is None:
            return 0.0
        if hasattr(value, "total_seconds"):
            return float(value.total_seconds())
        try:
            return float(value) / 10_000_000
        except Exception:
            return 0.0

    def get_metadata(self) -> Optional[dict]:
        if not self._refresh_session():
            return None
        try:
            props = self._run_async(self.session.try_get_media_properties_async())
            timeline = self.session.get_timeline_properties()
            duration = self._timespan_to_seconds(timeline.end_time)
            title = str(getattr(props, "title", "") or "")
            artist = str(getattr(props, "artist", "") or "")
            album = str(getattr(props, "album_title", "") or "")
            if not title:
                return None
            self._update_timeline_cache()
            return {"title": title, "artist": artist, "album": album, "duration": duration}
        except Exception:
            return None

    def get_position(self) -> float:
        if not self.session:
            return 0.0
        if self._cached_playing:
            return self._position_base + (time.monotonic() - self._position_checked_at)
        return self._position_base

    def is_playing(self) -> bool:
        if not self.session:
            return False
        return self._cached_playing

    @property
    def available(self) -> bool:
        return self.session is not None


# ═══════════════════════════════════════════════
#  API  lrclib.net
# ═══════════════════════════════════════════════

LRCLIB_BASE = "https://lrclib.net/api"


def search_lrclib(artist: str, title: str, album: str = "", duration: float = 0) -> Optional[dict]:
    """Busca la canción en lrclib y devuelve el objeto JSON o None."""
    headers = {"Lrclib-Client": "LyricsSyncTerminal/1.0 (github.com/friki-dev)"}

    # Intento 1: búsqueda exacta con get
    params: dict = {"track_name": title, "artist_name": artist}
    if album:
        params["album_name"] = album
    if duration > 0:
        params["duration"] = int(duration)

    try:
        r = requests.get(f"{LRCLIB_BASE}/get", params=params, headers=headers, timeout=10)
        if r.status_code == 200:
            data = r.json()
            if data.get("syncedLyrics") or data.get("plainLyrics"):
                return data
    except requests.RequestException:
        pass

    # Intento 2: búsqueda general
    try:
        r = requests.get(
            f"{LRCLIB_BASE}/search",
            params={"q": f"{artist} {title}"},
            headers=headers,
            timeout=10,
        )
        if r.status_code == 200:
            results = r.json()
            for item in results:
                if item.get("syncedLyrics") or item.get("plainLyrics"):
                    return item
    except requests.RequestException:
        pass

    return None


# ═══════════════════════════════════════════════
#  PARSER DE FORMATO LRC
# ═══════════════════════════════════════════════

LRC_PATTERN = re.compile(r"\[(\d{2}):(\d{2})\.(\d{2,3})\](.*)")


def parse_lrc(lrc_text: str) -> list[tuple[float, str]]:
    """
    Parsea el texto LRC y devuelve lista de (timestamp_segundos, línea).
    Ordenada por tiempo.
    """
    lines = []
    for raw_line in lrc_text.splitlines():
        m = LRC_PATTERN.match(raw_line.strip())
        if m:
            minutes = int(m.group(1))
            seconds = int(m.group(2))
            centiseconds = int(m.group(3))
            # Normalizar a 2 dígitos de centisegundos
            if len(m.group(3)) == 3:
                centiseconds = centiseconds / 10
            ts = minutes * 60 + seconds + centiseconds / 100
            text = m.group(4).strip()
            lines.append((ts, text))
    lines.sort(key=lambda x: x[0])
    return lines


def plain_to_timed(plain: str, duration: float) -> list[tuple[float, str]]:
    """Convierte letras sin timestamps a timestamps uniformes."""
    lines = [l for l in plain.splitlines() if l.strip()]
    if not lines or duration <= 0:
        interval = 3.0
    else:
        interval = max(2.0, duration / max(len(lines), 1))
    return [(i * interval, line) for i, line in enumerate(lines)]

# ═══════════════════════════════════════════════
#  RENDERIZADO HACKER EN TERMINAL
# ═══════════════════════════════════════════════

GLITCH_CHARS = "!@#$%^&*<>?/\\|~`░▒▓█▄▀■□●○◆◇"

def glitch_text(text: str, intensity: float = 0.15) -> str:
    """Aplica efecto glitch aleatorio a un texto."""
    import random
    result = []
    for ch in text:
        if ch != " " and random.random() < intensity:
            result.append(random.choice(GLITCH_CHARS))
        else:
            result.append(ch)
    return "".join(result)


def get_current_line_index(lyrics: list[tuple[float, str]], position: float, preroll: float = 0.0) -> int:
    """Devuelve el índice de la línea actual según la posición."""
    idx = 0
    position += max(0.0, preroll)
    for i, (ts, _) in enumerate(lyrics):
        if ts <= position:
            idx = i
        else:
            break
    return idx


def build_display(
    lyrics: list[tuple[float, str]],
    current_idx: int,
    position: float,
    duration: float,
    meta: dict,
    context_lines: int = 4,
    glitch: bool = False,
    sync_position: Optional[float] = None,
    color_follow: bool = False,
    fill_ratio: float = 0.75,
) -> Group:
    """Construye el panel rich con el display de letras sincronizadas."""
    import random
    import textwrap

    term_width = console.width or 80
    term_height = console.height or 24
    # Barra de progreso
    pct = min(position / duration, 1.0) if duration > 0 else 0
    bar_width = max(20, term_width - 20)
    filled = int(bar_width * pct)
    bar = Text()
    bar.append("  ")
    bar.append("━" * filled, style=f"bold {C_WHITE}")
    bar.append("╸", style=f"bold {C_WHITE}")
    bar.append("━" * (bar_width - filled - 1), style=C_DIM)
    bar.append(f"  {format_time(position)} / {format_time(duration)}", style=C_GRAY)

    # Líneas de letras
    lines_display = Text()
    total = len(lyrics)

    for offset in range(-context_lines, context_lines + 1):
        idx = current_idx + offset
        if idx < 0 or idx >= total:
            lines_display.append("\n")
            continue

        _, line_text = lyrics[idx]
        if not line_text:
            lines_display.append("\n")
            continue

        if offset == 0:
            # Línea activa — grande, brillante, con posible glitch
            display = glitch_text(line_text, 0.08) if glitch and random.random() < 0.3 else line_text
            lines_display.append("\n")
            lines_display.append(f"  ▌ {display}", style=f"bold {C_ACCENT}")
            lines_display.append("\n")
        elif abs(offset) == 1:
            lines_display.append(f"    {line_text}\n", style=C_WHITE)
        elif abs(offset) == 2:
            lines_display.append(f"    {line_text}\n", style=C_DIM)
        else:
            faded = f"    {line_text}\n"
            lines_display.append(faded, style=C_GRAY)

    def center_line(value: str) -> str:
        return value.center(max(1, term_width - 8))

    def spaced_context(value: str) -> str:
        return " ".join(value.upper())

    def footer_progress() -> Text:
        left = f"LRCLIB · linea {current_idx + 1}/{total}"
        progress_text = f"{format_time(position)} / {format_time(duration)}"
        pad = max(2, term_width - len(left) - len(progress_text) - 4)
        text = Text()
        text.append("  ")
        text.append(left, style=C_GRAY)
        text.append(" " * pad)
        text.append(progress_text, style=C_GRAY)
        return text

    def top_meta() -> Text:
        text = Text()
        text.append("  ♪ ", style=f"bold {C_WHITE}")
        text.append(meta.get("artist", "???"), style=f"bold {C_WHITE}")
        text.append("  //  ", style=C_DIM)
        text.append(meta.get("title", "???"), style=f"bold {C_WHITE}")
        return text

    def deco_line(char: str = "═") -> Text:
        width = max(12, term_width - 8)
        text = Text()
        third = max(1, width // 3)
        text.append("  ")
        text.append(char * third, style=f"bold {C_CYAN}")
        text.append(char * third, style=f"bold {C_PURPLE}")
        text.append(char * max(1, width - third * 2), style=f"bold {C_GOLD}")
        text.append("\n")
        return text

    def wrap_lyric(value: str, width: int) -> list[str]:
        if not value:
            return [""]
        return textwrap.wrap(
            value,
            width=max(16, width),
            break_long_words=False,
            break_on_hyphens=False,
        ) or [value]

    def emphasis_ranges(value: str) -> list[tuple[int, int]]:
        ranges = []
        for match in re.finditer(r"\([^)]*\)", value):
            ranges.append((match.start(), match.end()))
        return ranges

    def ascii_safe(value: str) -> str:
        import unicodedata
        normalized = unicodedata.normalize("NFKD", value)
        return normalized.encode("ascii", "ignore").decode("ascii") or value

    def karaoke_lines(value: str) -> list[str]:
        value = ascii_safe(value.upper())
        if KARAOKE_FONT:
            return KARAOKE_FONT.renderText(value).rstrip("\n").splitlines()
        return [value]

    def rendered_width(value: str) -> int:
        return max((len(part) for part in karaoke_lines(value)), default=len(value))

    def emphasis_columns(value: str, ranges: list[tuple[int, int]]) -> list[tuple[int, int]]:
        return [(rendered_width(value[:start]), rendered_width(value[:end])) for start, end in ranges]

    def append_karaoke_ascii_line(
        target: Text,
        ascii_line: str,
        fill_columns: int,
        columns: list[tuple[int, int]],
    ) -> None:
        idx = 0
        while idx < len(ascii_line):
            is_filled = idx < fill_columns
            is_emphasis = any(start <= idx < end for start, end in columns)
            next_idx = idx + 1
            while next_idx < len(ascii_line):
                next_filled = next_idx < fill_columns
                next_emphasis = any(start <= next_idx < end for start, end in columns)
                if next_filled != is_filled or next_emphasis != is_emphasis:
                    break
                next_idx += 1

            if is_emphasis and (is_filled or not color_follow):
                style = f"bold {C_PURPLE}"
            elif is_emphasis:
                style = f"bold {C_CYAN}"
            elif is_filled and color_follow:
                style = f"bold {C_PRIMARY}"
            else:
                style = f"bold {C_WHITE}"
            target.append(ascii_line[idx:next_idx], style=style)
            idx = next_idx

    def append_idle_animation(target: Text) -> None:
        frames = load_instrumental_frames()
        frame = frames[int(time.time() * 3) % len(frames)]
        max_height = max(12, min(28, (console.height or 24) - 10))
        max_width = max(48, min(96, (console.width or 80) - 8))
        frame = fit_ascii_frame(frame, max_width, max_height)
        target.append("\n")
        for line in frame:
            target.append(center_line(line) + "\n", style=f"bold {C_WHITE}")
        target.append("\n\n")
        target.append(center_line("I N S T R U M E N T A L") + "\n", style=f"bold {C_WHITE}")

    def append_karaoke_text_line(
        target: Text,
        line: str,
        reveal_count: int,
        ranges: list[tuple[int, int]],
    ) -> None:
        for idx, char in enumerate(line):
            is_filled = idx < reveal_count
            is_emphasis = any(start <= idx < end for start, end in ranges)
            if is_emphasis and is_filled:
                style = f"bold {C_PURPLE}"
            elif is_emphasis:
                style = f"bold {C_CYAN}"
            elif is_filled:
                style = f"bold {C_PRIMARY}"
            else:
                style = f"bold {C_WHITE}"
            target.append(char.upper(), style=style)
            if idx < len(line) - 1:
                target.append(" ")

    active_line = lyrics[current_idx][1] if 0 <= current_idx < total else ""
    next_line = lyrics[current_idx + 1][1] if current_idx + 1 < total else ""
    display = glitch_text(active_line, 0.08) if glitch and random.random() < 0.3 else active_line
    stage_width = min(max(64, int(term_width * 0.72)), max(32, term_width - 18))
    lyric_width = min(24, max(12, stage_width // 5))
    active_lines = wrap_lyric(display, lyric_width)
    next_lines = wrap_lyric(next_line, min(48, max(24, stage_width // 2))) if next_line else []

    phrase_start = lyrics[current_idx][0] if 0 <= current_idx < total else position
    phrase_end = lyrics[current_idx + 1][0] if current_idx + 1 < total else duration
    if phrase_end <= phrase_start:
        phrase_end = phrase_start + 2.0
    lyric_pos = position if sync_position is None else sync_position
    fill_ratio = min(1.0, max(0.35, fill_ratio))
    fill_duration = max(0.35, (phrase_end - phrase_start) * fill_ratio)
    phrase_progress = min(1.0, max(0.0, (lyric_pos - phrase_start) / fill_duration))
    reveal_chars = int(len(display) * phrase_progress)

    lines_display = Text()
    ascii_blocks = [karaoke_lines(line) for line in active_lines]
    ascii_line_count = sum(len(block) + 1 for block in ascii_blocks)
    used_lines = ascii_line_count + (len(next_lines) if next_lines else 1) + 4
    top_pad = max(2, (term_height - used_lines - 6) // 2)
    lines_display.append("\n" * top_pad)
    if not display.strip():
        append_idle_animation(lines_display)
    else:
        consumed = 0
        for line, ascii_block in zip(active_lines, ascii_blocks):
            line_reveal = max(0, min(len(line), reveal_chars - consumed))
            line_progress = min(1.0, line_reveal / max(1, len(line)))
            ranges = emphasis_ranges(line)
            columns = emphasis_columns(line, ranges)
            block_width = max((len(part) for part in ascii_block), default=len(line))
            fill_columns = int(block_width * line_progress)
            for ascii_line in ascii_block:
                left_pad = max(0, (term_width - 8 - len(ascii_line)) // 2)
                lines_display.append(" " * left_pad)
                append_karaoke_ascii_line(lines_display, ascii_line, fill_columns, columns)
                lines_display.append("\n")
            lines_display.append("\n\n")
            consumed += len(line)
    lines_display.append("\n")
    for line in next_lines[:1]:
        lines_display.append(center_line(spaced_context(line)) + "\n", style=C_GRAY)
    bottom_pad = max(0, term_height - top_pad - used_lines - 7)
    lines_display.append("\n" * bottom_pad)

    # Footer con info
    footer = footer_progress()

    content = Text()
    content.append_text(top_meta())
    content.append("\n")
    content.append_text(lines_display)
    content.append_text(footer)

    return Group(content)


LOADING_FRAMES = ["|", "/", "-", "\\"]


def build_loading_panel(meta: dict, message: str = "Cargando letra") -> Group:
    """Pantalla temporal mientras se buscan letras de una cancion."""
    term_width = console.width or 80
    term_height = console.height or 24
    spinner = LOADING_FRAMES[int(time.time() * 8) % len(LOADING_FRAMES)]

    def center(value: str) -> str:
        return value.center(max(1, term_width))

    content = Text()
    content.append("  ♪ ", style=f"bold {C_WHITE}")
    content.append(meta.get("artist", "???"), style=f"bold {C_WHITE}")
    content.append("  //  ", style=C_DIM)
    content.append(meta.get("title", "???"), style=f"bold {C_WHITE}")
    content.append("\n")

    top_pad = max(3, term_height // 3)
    content.append("\n" * top_pad)
    content.append(center(f"[ {spinner} ]") + "\n\n", style=f"bold {C_WHITE}")
    content.append(center(message.upper()) + "\n", style=f"bold {C_WHITE}")
    content.append(center("BUSCANDO LRC SINCRONIZADO") + "\n", style=C_GRAY)
    content.append("\n" * max(1, term_height - top_pad - 8))
    content.append("  LRCLIB · buscando", style=C_GRAY)
    return Group(content)


# ═══════════════════════════════════════════════
#  MODO SIMULACIÓN (sin reproductor real)
# ═══════════════════════════════════════════════

class SimulatedPlayer:
    """Simula un reproductor para pruebas."""

    def __init__(self, duration: float = 240.0):
        self._start = time.time()
        self._duration = duration
        self._playing = True

    def get_position(self) -> float:
        return min(time.time() - self._start, self._duration)

    def is_playing(self) -> bool:
        return self.get_position() < self._duration

    @property
    def available(self) -> bool:
        return True


# ═══════════════════════════════════════════════
#  INPUT NO BLOQUEANTE (para capturar 'q')
# ═══════════════════════════════════════════════

_quit_flag = threading.Event()

def _listen_quit():
    """Hilo que espera 'q' + Enter para salir."""
    while not _quit_flag.is_set():
        try:
            line = sys.stdin.readline()
            if line.strip().lower() in ("q", "quit", "exit"):
                _quit_flag.set()
                break
        except Exception:
            break


# ═══════════════════════════════════════════════
#  PANTALLA DE BIENVENIDA
# ═══════════════════════════════════════════════

BANNER = r"""
  ██╗  ██╗ █████╗ ██████╗  █████╗  ██████╗ ██╗  ██╗███████╗
  ██║ ██╔╝██╔══██╗██╔══██╗██╔══██╗██╔═══██╗██║ ██╔╝██╔════╝
  █████╔╝ ███████║██████╔╝███████║██║   ██║█████╔╝ █████╗  
  ██╔═██╗ ██╔══██║██╔══██╗██╔══██║██║   ██║██╔═██╗ ██╔══╝  
  ██║  ██╗██║  ██║██║  ██║██║  ██║╚██████╔╝██║  ██╗███████╗
  ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝╚══════╝
             S Y N C  //  terminal  karaoke  v1.0
"""


def print_banner():
    console.print(f"[bold {C_PRIMARY}]{BANNER}[/]")
    console.print(f"[{C_DIM}]  {'─' * 60}[/]\n")


# ═══════════════════════════════════════════════
#  FLUJO PRINCIPAL
# ═══════════════════════════════════════════════

def get_song_info_manual() -> dict:
    """Pide al usuario artista y título manualmente."""
    console.print(f"\n[bold {C_CYAN}]  // MODO MANUAL[/]")
    console.print(f"[{C_DIM}]  Escribe los datos de la canción:[/]\n")
    artist = console.input(f"  [{C_GOLD}]Artista >[/] ").strip()
    title  = console.input(f"  [{C_GOLD}]Canción >[/] ").strip()
    album  = console.input(f"  [{C_GRAY}]Álbum   >[/] [{C_DIM}](opcional)[/] ").strip()
    console.print()
    return {"artist": artist, "title": title, "album": album, "duration": 0}


def get_song_info_mpris() -> Optional[dict]:
    """Obtiene info de la canción vía MPRIS D-Bus."""
    if not DBUS_AVAILABLE:
        return None
    console.print(f"[{C_DIM}]  Buscando reproductor MPRIS...[/]")
    player = MPRISPlayer()
    if not player.available:
        console.print(f"[{C_ORANGE}]  ⚠  No se encontró ningún reproductor activo.[/]")
        return None
    meta = player.get_metadata()
    if not meta or not meta.get("title"):
        console.print(f"[{C_ORANGE}]  ⚠  El reproductor no reporta metadatos.[/]")
        return None
    return meta


def get_song_info_windows() -> Optional[dict]:
    """Obtiene info de la cancion desde las sesiones multimedia de Windows."""
    if platform.system() != "Windows" or not WINRT_AVAILABLE:
        return None
    console.print(f"[{C_DIM}]  Buscando sesion multimedia de Windows...[/]")
    player = WindowsMediaPlayer()
    if not player.available:
        console.print(f"[{C_ORANGE}]  No se encontro ninguna sesion multimedia activa.[/]")
        return None
    meta = player.get_metadata()
    if not meta or not meta.get("title"):
        console.print(f"[{C_ORANGE}]  La sesion no reporta metadatos.[/]")
        return None
    return meta


def get_auto_player_and_meta() -> tuple[Optional[object], Optional[dict]]:
    """Detecta el reproductor activo segun el sistema operativo."""
    if platform.system() == "Windows":
        if not WINRT_AVAILABLE:
            console.print(f"[{C_ORANGE}]  Para detectar canciones en Windows instala: pip install winrt-Windows.Media.Control[/]")
        player = WindowsMediaPlayer()
        meta = player.get_metadata() if player.available else None
        if meta:
            return player, meta

    meta = get_song_info_mpris()
    if meta:
        return MPRISPlayer(), meta

    return None, None


def song_key(meta: Optional[dict]) -> tuple[str, str, str]:
    """Clave estable para saber si cambio la cancion."""
    if not meta:
        return ("", "", "")
    return (
        str(meta.get("artist", "")).strip().lower(),
        str(meta.get("title", "")).strip().lower(),
        str(meta.get("album", "")).strip().lower(),
    )


def run_lyrics(
    meta: dict,
    player=None,
    sync_offset: float = 0.35,
    color_follow: bool = False,
    fill_ratio: float = 0.75,
    line_preroll: float = 0.35,
):
    """
    Obtiene las letras y las muestra sincronizadas.
    `player` debe tener .get_position() y .is_playing()
    """
    def load_current_lyrics(current_meta: dict) -> Optional[tuple[list[tuple[float, str]], float]]:
        artist = current_meta.get("artist", "")
        title = current_meta.get("title", "")
        album = current_meta.get("album", "")
        duration = current_meta.get("duration", 0)

        result = search_lrclib(artist, title, album, duration)
        if not result:
            return None

        synced_lrc = result.get("syncedLyrics", "")
        plain_lrc = result.get("plainLyrics", "")
        real_duration = result.get("duration", duration) or duration

        if synced_lrc:
            parsed = parse_lrc(synced_lrc)
        elif plain_lrc:
            parsed = plain_to_timed(plain_lrc, real_duration)
        else:
            return None

        if not parsed:
            return None
        return parsed, real_duration

    artist   = meta.get("artist", "")
    title    = meta.get("title", "")
    album    = meta.get("album", "")
    duration = meta.get("duration", 0)

    console.print(f"\n[{C_PRIMARY}]  Buscando letras para:[/] "
                  f"[bold {C_WHITE}]{artist}[/] — [{C_GOLD}]{title}[/]")

    result = search_lrclib(artist, title, album, duration)

    if not result:
        console.print(f"[bold {C_RED}]  ✗  No se encontraron letras en lrclib.[/]")
        sys.exit(1)

    synced_lrc  = result.get("syncedLyrics", "")
    plain_lrc   = result.get("plainLyrics", "")
    real_dur    = result.get("duration", duration) or duration

    if synced_lrc:
        lyrics = parse_lrc(synced_lrc)
        console.print(f"[{C_PRIMARY}]  ✓  Letras sincronizadas (LRC) obtenidas. "
                      f"[{C_DIM}]{len(lyrics)} líneas[/]")
    elif plain_lrc:
        lyrics = plain_to_timed(plain_lrc, real_dur)
        console.print(f"[{C_ORANGE}]  ~  Solo letras sin tiempo. Usando distribución uniforme.[/]")
    else:
        console.print(f"[bold {C_RED}]  ✗  Las letras están vacías.[/]")
        sys.exit(1)

    if not lyrics:
        console.print(f"[bold {C_RED}]  ✗  No se pudieron parsear las letras.[/]")
        sys.exit(1)

    if player is None:
        player = SimulatedPlayer(real_dur)

    console.print(f"\n[{C_DIM}]  Escribe [bold {C_RED}]q[/][{C_DIM}] + Enter para salir.[/]\n")
    time.sleep(1.5)

    # Lanzar hilo de escucha
    quit_thread = threading.Thread(target=_listen_quit, daemon=True)
    quit_thread.start()

    # ── Loop de display ──
    REFRESH_RATE = 0.10  # segundos entre refresco

    with Live(
        console=console,
        refresh_per_second=int(1 / REFRESH_RATE),
        screen=True,
    ) as live:
        last_glitch = time.time()
        glitch_active = False
        current_key = song_key(meta)
        last_meta_check = 0.0

        while not _quit_flag.is_set():
            raw_pos = player.get_position()
            pos = max(0.0, raw_pos + sync_offset)

            # Activar glitch breve al cambiar de línea
            now = time.time()

            if hasattr(player, "get_metadata") and now - last_meta_check >= 1.0:
                last_meta_check = now
                new_meta = player.get_metadata()
                new_key = song_key(new_meta)
                if new_meta and new_key != current_key:
                    meta = new_meta
                    live.update(build_loading_panel(meta, "Cargando letra de la nueva cancion"))
                    loaded = load_current_lyrics(meta)
                    if loaded:
                        current_key = new_key
                        lyrics, real_dur = loaded
                        if hasattr(run_lyrics, "_prev_idx"):
                            delattr(run_lyrics, "_prev_idx")
                        last_glitch = now
                        glitch_active = True
                    else:
                        live.update(build_loading_panel(meta, "No encontre letra para esta cancion"))
                        lyrics = []
                        time.sleep(2.0)
                        continue

            if not lyrics:
                live.update(build_loading_panel(meta, "Esperando letra o nueva cancion"))
                time.sleep(REFRESH_RATE)
                continue

            current_idx = get_current_line_index(lyrics, pos, line_preroll)
            if now - last_glitch > 0.1:
                glitch_active = False
            
            # Detectar cambio de línea para el glitch
            if hasattr(run_lyrics, "_prev_idx") and run_lyrics._prev_idx != current_idx:
                glitch_active = True
                last_glitch = now
            run_lyrics._prev_idx = current_idx

            panel = build_display(
                lyrics,
                current_idx,
                raw_pos,
                real_dur,
                meta,
                context_lines=4,
                glitch=glitch_active,
                sync_position=pos,
                color_follow=color_follow,
                fill_ratio=fill_ratio,
            )
            live.update(panel)

            if pos >= real_dur and real_dur > 0:
                # Fin de canción
                time.sleep(REFRESH_RATE)
                # Si MPRIS sigue activo, buscar nueva canción
                if hasattr(player, "get_metadata"):
                    continue
                break

            time.sleep(REFRESH_RATE)

    console.print(f"\n[bold {C_PRIMARY}]  // FIN DE SESIÓN[/]\n")


# ═══════════════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description="Karaoke sincronizado en terminal  //  powered by lrclib.net",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
Modos de uso:
  python3 lyrics_sync.py              Auto-detección vía Windows Media Session o MPRIS
  python3 lyrics_sync.py --manual     Introduce artista y canción
  python3 lyrics_sync.py --artist "Radiohead" --title "Creep"
  python3 lyrics_sync.py --simulate   Simula reproducción desde segundo 0
        """,
    )
    parser.add_argument("--manual",   action="store_true", help="Entrada manual de artista/canción")
    parser.add_argument("--simulate", action="store_true", help="Simular reproductor (sin reproductor real)")
    parser.add_argument("--artist",   type=str, default="", help="Artista")
    parser.add_argument("--title",    type=str, default="", help="Título")
    parser.add_argument("--album",    type=str, default="", help="Álbum (opcional)")
    parser.add_argument("--offset",   type=float, default=0.35, help="Ajuste de sincronizacion en segundos; positivo adelanta la letra")
    parser.add_argument("--font",     type=str, default="small", choices=sorted(FONT_PRESETS.keys()), help="Tipografia del karaoke")
    parser.add_argument("--list-fonts", action="store_true", help="Mostrar tipografias disponibles y salir")
    parser.add_argument("--color-follow", action="store_true", help="Activar seguimiento de letra en verde")
    parser.add_argument("--fill-ratio", type=float, default=0.75, help="Porcentaje del intervalo usado para rellenar cada linea; 0.75 completa antes del siguiente verso")
    parser.add_argument("--line-preroll", type=float, default=0.35, help="Segundos antes para mostrar la siguiente linea")
    args = parser.parse_args()

    if args.list_fonts:
        print_font_presets()
        return

    set_karaoke_font(args.font)

    # Manejar Ctrl+C limpiamente
    signal.signal(signal.SIGINT, lambda s, f: (_quit_flag.set(), sys.exit(0)))

    print_banner()

    # ── Determinar fuente de metadatos ──
    if args.artist and args.title:
        meta = {"artist": args.artist, "title": args.title,
                "album": args.album, "duration": 0}
        player = SimulatedPlayer()

    elif args.manual:
        meta = get_song_info_manual()
        player = SimulatedPlayer()

    elif args.simulate:
        # Canción de demo
        meta = {"artist": "Radiohead", "title": "Creep",
                "album": "Pablo Honey", "duration": 238}
        player = SimulatedPlayer(238)

    else:
        # Auto-deteccion: Windows Media Session o MPRIS segun el sistema.
        player, meta = get_auto_player_and_meta()
        if not meta:
            console.print(f"\n[{C_ORANGE}]  No se detectó reproductor. Cambiando a modo manual...[/]\n")
            meta = get_song_info_manual()
            player = SimulatedPlayer()

    console.print(
        f"  [{C_DIM}]Canción:[/] [{C_GOLD}]{meta.get('artist')}[/] — "
        f"[{C_WHITE}]{meta.get('title')}[/]"
    )

    run_lyrics(
        meta,
        player,
        sync_offset=args.offset,
        color_follow=args.color_follow,
        fill_ratio=args.fill_ratio,
        line_preroll=args.line_preroll,
    )


if __name__ == "__main__":
    main()

