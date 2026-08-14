#!/usr/bin/env python3
# =============================================================================
# PITAIL-COCKPIT — Aktywny Pomocnik Operacyjny
# =============================================================================
# Hardware : Raspberry Pi Zero 2W + WaveShare 3.5" LCD (B) Rev 2.0
# Display  : /dev/fb1 — 480x320, framebuffer bezpośredni (bez X11)
# Touch    : ADS7846 via SDL evdev (/dev/input/touchscreen)
# Autor    : Strefa 360 / Majkel
# =============================================================================

import os
import sys
import time
import threading
import subprocess
import socket
import struct
import fcntl
import psutil
from datetime import datetime
from collections import deque

# --- SDL MUSI być ustawione PRZED importem pygame ---
os.environ['SDL_VIDEODRIVER']  = 'fbcon'
os.environ['SDL_FBDEV']        = '/dev/fb1'
os.environ['SDL_MOUSEDRV']     = 'evdev'
os.environ['SDL_MOUSEDEV']     = '/dev/input/touchscreen'
os.environ['DISPLAY']          = ''

import pygame
import pygame.font

# =============================================================================
# KONFIGURACJA GLOBALNA
# =============================================================================

SCREEN_W, SCREEN_H = 480, 320
FPS_TARGET          = 12     # SPI LCD — 12fps wystarczy, mniej obciąża CPU
REFRESH_METRICS     = 1.5    # sekundy między odświeżeniem metryk
REFRESH_NET         = 2.0    # sekundy między odświeżeniem sieci
TIMELINE_MAX        = 40     # ile eventów trzymamy w buforze
LOG_FILE            = '/var/log/pitail-cockpit.log'

# --- Paleta kolorów: Cyber Military (phosphor green + amber alerts) ---
C = {
    'bg':        (  8,   8,  12),   # prawie czarne tło
    'bg2':       ( 15,  18,  25),   # panel tło
    'bg3':       ( 20,  25,  35),   # alternating row
    'border':    ( 30,  45,  60),   # ramki
    'green':     (  0, 230,  80),   # primary: phosphor green
    'green_dim': (  0, 100,  40),   # dim green
    'amber':     (255, 180,   0),   # ostrzeżenia
    'red':       (220,  30,  30),   # alerty
    'cyan':      (  0, 200, 220),   # akcenty
    'white':     (220, 225, 230),   # tekst główny
    'gray':      (100, 110, 120),   # tekst drugorzędny
    'blue':      ( 50, 100, 220),   # info
}

# =============================================================================
# MODUŁ DANYCH — zbiera metryki w tle
# =============================================================================

class SystemData:
    """Wątek zbierający dane systemowe — nigdy nie blokuje renderera."""

    def __init__(self):
        self.lock = threading.Lock()
        self._running = True

        # --- Dane systemowe ---
        self.cpu_pct     = 0.0
        self.mem_pct     = 0.0
        self.mem_used_mb = 0
        self.mem_total_mb= 0
        self.temp_c      = 0.0
        self.load_1      = 0.0
        self.load_5      = 0.0
        self.uptime_str  = '0d 0h 0m'
        self.hostname    = socket.gethostname()

        # --- Interfejsy sieciowe ---
        self.interfaces  = {}   # {name: {'ip': str, 'up': bool, 'rx': int, 'tx': int}}
        self._prev_net   = None

        # --- Procesy ---
        self.top_procs   = []   # [(name, cpu%, mem_mb)]

        # --- Tactical Timeline — innowacyjna funkcja ---
        self.timeline    = deque(maxlen=TIMELINE_MAX)
        self._prev_conns = set()

        # --- SSH sesje ---
        self.ssh_count   = 0

        # Pierwsze wypełnienie synchronicznie
        self._collect_metrics()
        self._collect_network()
        self._collect_timeline()

        # Uruchom wątki tła
        threading.Thread(target=self._loop_metrics, daemon=True).start()
        threading.Thread(target=self._loop_network, daemon=True).start()

    # -------------------------------------------------------------------------
    # WĄTEK METRYK SYSTEMOWYCH
    # -------------------------------------------------------------------------

    def _loop_metrics(self):
        while self._running:
            self._collect_metrics()
            time.sleep(REFRESH_METRICS)

    def _collect_metrics(self):
        cpu  = psutil.cpu_percent(interval=None)
        mem  = psutil.virtual_memory()
        load = psutil.getloadavg()
        boot = psutil.boot_time()
        up_s = int(time.time() - boot)
        up_d, rem   = divmod(up_s, 86400)
        up_h, rem   = divmod(rem, 3600)
        up_m        = rem // 60

        # Temperatura CPU — BCM2710 na Zero 2W
        temp = 0.0
        try:
            with open('/sys/class/thermal/thermal_zone0/temp') as f:
                temp = int(f.read().strip()) / 1000.0
        except Exception:
            pass

        # SSH sessions
        ssh_count = 0
        try:
            for c in psutil.net_connections(kind='tcp'):
                if c.laddr.port == 22 and c.status == 'ESTABLISHED':
                    ssh_count += 1
        except Exception:
            pass

        # Top procesy wg CPU
        procs = []
        try:
            for p in psutil.process_iter(['name', 'cpu_percent', 'memory_info']):
                try:
                    procs.append((
                        p.info['name'][:16],
                        p.info['cpu_percent'],
                        p.info['memory_info'].rss // (1024*1024)
                    ))
                except Exception:
                    pass
            procs.sort(key=lambda x: x[1], reverse=True)
            procs = [p for p in procs if p[1] > 0.0][:4]
        except Exception:
            pass

        with self.lock:
            self.cpu_pct      = cpu
            self.mem_pct      = mem.percent
            self.mem_used_mb  = mem.used // (1024*1024)
            self.mem_total_mb = mem.total // (1024*1024)
            self.temp_c       = temp
            self.load_1       = load[0]
            self.load_5       = load[1]
            self.uptime_str   = f'{up_d}d {up_h:02d}h {up_m:02d}m'
            self.ssh_count    = ssh_count
            self.top_procs    = procs

    # -------------------------------------------------------------------------
    # WĄTEK SIECI
    # -------------------------------------------------------------------------

    def _loop_network(self):
        while self._running:
            self._collect_network()
            self._collect_timeline()
            time.sleep(REFRESH_NET)

    def _collect_network(self):
        """Zbiera statusy interfejsów + transfer."""
        ifaces = {}
        try:
            addrs   = psutil.net_if_addrs()
            stats   = psutil.net_if_stats()
            io_now  = psutil.net_io_counters(pernic=True)

            for name in stats:
                if name == 'lo':
                    continue
                ip = '—'
                for addr in addrs.get(name, []):
                    if addr.family == socket.AF_INET:
                        ip = addr.address
                        break
                up  = stats[name].isup
                rx  = io_now.get(name, None)
                ifaces[name] = {
                    'ip':  ip,
                    'up':  up,
                    'rx':  rx.bytes_recv if rx else 0,
                    'tx':  rx.bytes_sent if rx else 0,
                }
        except Exception:
            pass

        with self.lock:
            self.interfaces = ifaces

    # -------------------------------------------------------------------------
    # TACTICAL TIMELINE — innowacyjna funkcja
    # Śledzi nowe połączenia TCP/UDP w czasie rzeczywistym
    # -------------------------------------------------------------------------

    def _collect_timeline(self):
        """
        Porównuje aktywne połączenia z poprzednim snapshoten.
        Każda nowa/zamknięta sesja ląduje w timeline jako event.
        To daje analitykowi real-time feed aktywności sieciowej
        bez otwierania dodatkowego terminala.
        """
        try:
            curr_conns = set()
            for c in psutil.net_connections(kind='inet'):
                if c.status in ('ESTABLISHED', 'LISTEN') and c.raddr:
                    key = (c.laddr.port, c.raddr.ip, c.raddr.port, c.status)
                    curr_conns.add(key)

            if self._prev_conns:
                new_conn  = curr_conns - self._prev_conns
                gone_conn = self._prev_conns - curr_conns

                now_str = datetime.now().strftime('%H:%M:%S')

                for (lport, rip, rport, status) in new_conn:
                    event = {
                        'time':  now_str,
                        'type':  'CONN',
                        'color': C['green'],
                        'text':  f'→ {rip}:{rport} [:{lport}]',
                    }
                    with self.lock:
                        self.timeline.appendleft(event)

                for (lport, rip, rport, status) in gone_conn:
                    event = {
                        'time':  now_str,
                        'type':  'DISC',
                        'color': C['gray'],
                        'text':  f'✕ {rip}:{rport} [:{lport}]',
                    }
                    with self.lock:
                        self.timeline.appendleft(event)

            self._prev_conns = curr_conns

        except Exception:
            pass

    def stop(self):
        self._running = False

    def snapshot(self):
        """Zwraca atomowy snapshot danych (thread-safe)."""
        with self.lock:
            return {
                'cpu':       self.cpu_pct,
                'mem_pct':   self.mem_pct,
                'mem_used':  self.mem_used_mb,
                'mem_total': self.mem_total_mb,
                'temp':      self.temp_c,
                'load1':     self.load_1,
                'load5':     self.load_5,
                'uptime':    self.uptime_str,
                'hostname':  self.hostname,
                'ifaces':    dict(self.interfaces),
                'procs':     list(self.top_procs),
                'timeline':  list(self.timeline),
                'ssh':       self.ssh_count,
            }

# =============================================================================
# AKCJE PRZYCISKÓW
# =============================================================================

def action_kill_switch():
    """Blokuje cały ruch sieciowy — emergency off."""
    subprocess.Popen(['sudo', 'iptables', '-F'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.Popen(['sudo', 'iptables', '-P', 'INPUT',   'DROP'], stdout=subprocess.DEVNULL)
    subprocess.Popen(['sudo', 'iptables', '-P', 'OUTPUT',  'DROP'], stdout=subprocess.DEVNULL)
    subprocess.Popen(['sudo', 'iptables', '-P', 'FORWARD', 'DROP'], stdout=subprocess.DEVNULL)
    return 'KILL-SWITCH: AKTYWNY'

def action_net_restart():
    """Restart networkingManagera."""
    subprocess.Popen(['sudo', 'systemctl', 'restart', 'networking'], stdout=subprocess.DEVNULL)
    return 'NET: restart...'

def action_iptables_reset():
    """Przywraca domyślne reguły iptables."""
    subprocess.Popen(['sudo', 'iptables', '-F'],                      stdout=subprocess.DEVNULL)
    subprocess.Popen(['sudo', 'iptables', '-P', 'INPUT',   'ACCEPT'], stdout=subprocess.DEVNULL)
    subprocess.Popen(['sudo', 'iptables', '-P', 'OUTPUT',  'ACCEPT'], stdout=subprocess.DEVNULL)
    return 'IPT: reset → ACCEPT'

def action_show_ip():
    """Zwraca publiczne IP (jeśli WiFi/eth dostępne)."""
    try:
        result = subprocess.run(
            ['curl', '-s', '--max-time', '3', 'https://api.ipify.org'],
            capture_output=True, text=True, timeout=4
        )
        return f'PUB: {result.stdout.strip()}'
    except Exception:
        return 'PUB: brak połączenia'

# =============================================================================
# RENDERER — rysuje ekran co klatkę
# =============================================================================

class Renderer:
    """Rysuje cały interfejs na pygame Surface → fb1."""

    def __init__(self, screen, fonts):
        self.screen  = screen
        self.f       = fonts          # {'big', 'med', 'small', 'tiny'}
        self.flash   = {}             # {button_id: deadline_ts}

    # -------------------------------------------------------------------------
    # HELPERS
    # -------------------------------------------------------------------------

    def _bar(self, x, y, w, h, pct, color, bg=None):
        """Rysuje pasek procentowy z zaokrąglonymi rogami (2px)."""
        bg = bg or C['bg3']
        pygame.draw.rect(self.screen, bg,    (x, y, w, h), border_radius=2)
        filled = int(w * min(pct, 100) / 100)
        if filled > 0:
            pygame.draw.rect(self.screen, color, (x, y, filled, h), border_radius=2)

    def _label(self, text, x, y, font, color, align='left'):
        surf = font.render(str(text), True, color)
        if align == 'right':
            x -= surf.get_width()
        elif align == 'center':
            x -= surf.get_width() // 2
        self.screen.blit(surf, (x, y))
        return surf.get_width()

    def _hline(self, y, color=None):
        color = color or C['border']
        pygame.draw.line(self.screen, color, (0, y), (SCREEN_W, y))

    def _vline(self, x, y1, y2, color=None):
        color = color or C['border']
        pygame.draw.line(self.screen, color, (x, y1), (x, y2))

    def _panel(self, x, y, w, h, color=None):
        color = color or C['bg2']
        pygame.draw.rect(self.screen, color, (x, y, w, h))
        pygame.draw.rect(self.screen, C['border'], (x, y, w, h), 1)

    # -------------------------------------------------------------------------
    # SEKCJE LAYOUTU
    # -------------------------------------------------------------------------

    def draw_header(self, d):
        """Pasek nagłówka: hostname | czas | SSH count."""
        pygame.draw.rect(self.screen, (12, 18, 28), (0, 0, SCREEN_W, 24))
        pygame.draw.line(self.screen, C['green_dim'], (0, 23), (SCREEN_W, 23))

        now = datetime.now().strftime('%H:%M:%S')
        self._label('◈ PITAIL-COCKPIT', 6, 4, self.f['small'], C['green'])
        self._label(f'SSH:{d["ssh"]}', 210, 4, self.f['small'], C['cyan'])
        self._label(d['hostname'][:20], 260, 4, self.f['small'], C['gray'])
        self._label(now, SCREEN_W - 6, 4, self.f['small'], C['amber'], align='right')

    def draw_metrics(self, d):
        """4 widżety: CPU | MEM | TEMP | LOAD."""
        y0, h = 26, 52
        # CPU
        self._panel(0, y0, 118, h)
        cpu   = d['cpu']
        color = C['red'] if cpu > 85 else C['amber'] if cpu > 65 else C['green']
        self._label('CPU', 6, y0+4, self.f['tiny'], C['gray'])
        self._label(f'{cpu:.0f}%', 110, y0+4, self.f['small'], color, align='right')
        self._bar(6, y0+22, 106, 8, cpu, color)
        self._label(f'ld {d["load1"]:.2f}/{d["load5"]:.2f}', 6, y0+35, self.f['tiny'], C['gray'])

        # MEM
        self._panel(120, y0, 118, h)
        mem   = d['mem_pct']
        mcolor = C['red'] if mem > 85 else C['amber'] if mem > 70 else C['cyan']
        self._label('MEM', 126, y0+4, self.f['tiny'], C['gray'])
        self._label(f'{mem:.0f}%', 230, y0+4, self.f['small'], mcolor, align='right')
        self._bar(126, y0+22, 106, 8, mem, mcolor)
        self._label(f'{d["mem_used"]}M/{d["mem_total"]}M', 126, y0+35, self.f['tiny'], C['gray'])

        # TEMP
        self._panel(240, y0, 118, h)
        temp   = d['temp']
        tcolor = C['red'] if temp > 75 else C['amber'] if temp > 60 else C['green']
        self._label('TEMP', 246, y0+4, self.f['tiny'], C['gray'])
        self._label(f'{temp:.1f}°C', 350, y0+4, self.f['small'], tcolor, align='right')
        self._bar(246, y0+22, 106, 8, min(temp, 100), tcolor)
        t_bar_label = '▓' * int(temp / 10)
        self._label(t_bar_label[:10], 246, y0+35, self.f['tiny'], tcolor)

        # UPTIME
        self._panel(360, y0, 120, h)
        self._label('UP', 366, y0+4, self.f['tiny'], C['gray'])
        self._label(d['uptime'], 474, y0+4, self.f['tiny'], C['white'], align='right')
        # mini zegar kołowy (prostokąt = uptime progress dzisiaj)
        h_pct = (datetime.now().hour * 60 + datetime.now().minute) / (24*60) * 100
        self._bar(366, y0+22, 106, 8, h_pct, C['blue'])
        self._label(datetime.now().strftime('%d.%m.%Y'), 366, y0+35, self.f['tiny'], C['gray'])

    def draw_network(self, d):
        """Panel interfejsów sieciowych."""
        y0 = 82
        pygame.draw.rect(self.screen, C['bg2'], (0, y0, 240, 94))
        pygame.draw.rect(self.screen, C['border'], (0, y0, 240, 94), 1)
        self._label('◈ INTERFEJSY', 6, y0+3, self.f['tiny'], C['green_dim'])
        self._hline(y0+14, C['border'])

        ifaces = d['ifaces']
        row_h  = 18
        for i, (name, info) in enumerate(list(ifaces.items())[:4]):
            ry = y0 + 16 + i * row_h
            up = info['up']
            status_col = C['green'] if up else C['red']
            status_sym = '▲' if up else '▼'
            # Indicator dot
            pygame.draw.circle(self.screen, status_col, (12, ry + 7), 4)
            self._label(f'{name[:6]:<6}', 20, ry+1, self.f['tiny'], C['white'])
            ip_str = info['ip'] if up else 'DOWN'
            ip_col = C['cyan'] if up else C['gray']
            self._label(ip_str[:15], 70, ry+1, self.f['tiny'], ip_col)
            self._label(status_sym, 230, ry+1, self.f['tiny'], status_col, align='right')

        if not ifaces:
            self._label('brak interfejsów', 6, y0+28, self.f['tiny'], C['gray'])

    def draw_processes(self, d):
        """Top procesy wg CPU."""
        y0 = 82
        pygame.draw.rect(self.screen, C['bg2'], (242, y0, 238, 94))
        pygame.draw.rect(self.screen, C['border'], (242, y0, 238, 94), 1)
        self._label('◈ TOP PROCS', 248, y0+3, self.f['tiny'], C['green_dim'])
        self._hline(y0+14, C['border'])

        procs  = d['procs']
        row_h  = 18
        for i, (name, cpu, mem) in enumerate(procs[:4]):
            ry    = y0 + 16 + i * row_h
            # kolor wg CPU
            pcol  = C['red'] if cpu > 50 else C['amber'] if cpu > 20 else C['white']
            self._label(f'{name[:12]:<12}', 248, ry+1, self.f['tiny'], pcol)
            self._label(f'{cpu:5.1f}%', 420, ry+1, self.f['tiny'], pcol, align='right')
            self._label(f'{mem}M', 475, ry+1, self.f['tiny'], C['gray'], align='right')

        if not procs:
            self._label('brak aktywnych', 248, y0+28, self.f['tiny'], C['gray'])

    def draw_timeline(self, d):
        """
        TACTICAL TIMELINE — innowacyjna funkcja.
        Scrollowalny log eventów sieciowych (nowe/zamknięte połączenia)
        w czasie rzeczywistym, bez dodatkowego terminala.
        Daje analitykowi natychmiastowy wgląd w aktywność sieci.
        """
        y0, panel_h = 178, 82
        pygame.draw.rect(self.screen, (10, 12, 18), (0, y0, SCREEN_W, panel_h))
        pygame.draw.rect(self.screen, C['border'],  (0, y0, SCREEN_W, panel_h), 1)

        # Nagłówek z pulsującym wskaźnikiem
        pulse = C['green'] if int(time.time() * 2) % 2 == 0 else C['green_dim']
        pygame.draw.circle(self.screen, pulse, (10, y0+8), 4)
        self._label('TACTICAL TIMELINE — LIVE CONNECTIONS', 18, y0+2, self.f['tiny'], C['green_dim'])
        self._hline(y0+14, C['border'])

        events = d['timeline']
        if not events:
            self._label('awaiting network events...', 10, y0+24, self.f['tiny'], C['gray'])
        else:
            row_h = 14
            for i, ev in enumerate(events[:4]):
                ry = y0 + 16 + i * row_h
                self._label(ev['time'], 6,   ry, self.f['tiny'], C['gray'])
                badge_col = C['green'] if ev['type'] == 'CONN' else C['gray']
                self._label(ev['type'], 58,  ry, self.f['tiny'], badge_col)
                self._label(ev['text'][:38], 95, ry, self.f['tiny'], C['white'])

    def draw_buttons(self, buttons):
        """4 przyciski dotykowe na dole ekranu."""
        y0      = 262
        btn_w   = 118
        btn_h   = 34
        gap     = 2
        now     = time.time()

        for i, (label, action_name, color) in enumerate(buttons):
            x     = i * (btn_w + gap) + gap
            is_fl = self.flash.get(i, 0) > now
            bg    = color if is_fl else C['bg2']
            fg    = C['bg'] if is_fl else color
            border= color

            pygame.draw.rect(self.screen, bg,     (x, y0, btn_w, btn_h), border_radius=3)
            pygame.draw.rect(self.screen, border, (x, y0, btn_w, btn_h), 1, border_radius=3)
            self._label(label, x + btn_w//2, y0 + btn_h//2 - 6,
                        self.f['small'], fg, align='center')

        return y0, btn_h   # dla detekcji dotyku

    def draw_statusbar(self, msg):
        """Pasek statusu na samym dole."""
        pygame.draw.rect(self.screen, (5, 5, 8), (0, 298, SCREEN_W, 22))
        pygame.draw.line(self.screen, C['border'], (0, 298), (SCREEN_W, 298))
        if msg:
            self._label(f'› {msg}', 6, 302, self.f['tiny'], C['amber'])

    def flash_button(self, idx):
        self.flash[idx] = time.time() + 0.3

# =============================================================================
# GŁÓWNA PĘTLA
# =============================================================================

def main():
    # --- Init pygame bez dźwięku ---
    pygame.display.init()
    pygame.font.init()
    pygame.mouse.set_visible(False)

    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), 0, 16)
    pygame.display.set_caption('PiTail Cockpit')

    # --- Czcionki (monospace, wbudowane lub fallback) ---
    def load_font(size):
        for name in ['DejaVuSansMono', 'FreeMono', 'Monospace', None]:
            try:
                if name:
                    return pygame.font.SysFont(name, size, bold=False)
            except Exception:
                pass
        return pygame.font.Font(None, size)

    fonts = {
        'big':   load_font(22),
        'med':   load_font(16),
        'small': load_font(14),
        'tiny':  load_font(12),
    }

    # --- Dane i renderer ---
    data    = SystemData()
    rnd     = Renderer(screen, fonts)
    clock   = pygame.time.Clock()

    # --- Definicja przycisków: (etykieta, nazwa_akcji, kolor) ---
    BUTTONS = [
        ('KILL-SW',   action_kill_switch,    C['red']),
        ('NET RST',   action_net_restart,    C['amber']),
        ('IPT RST',   action_iptables_reset, C['blue']),
        ('PUB IP',    action_show_ip,        C['cyan']),
    ]

    status_msg      = ''
    status_deadline = 0.0
    BTN_Y0          = 262
    BTN_H           = 34
    BTN_W           = 118

    running = True
    while running:
        # --- Eventy (touch/klawiatura) ---
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False

            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_q:
                    running = False

            elif ev.type == pygame.MOUSEBUTTONDOWN:
                mx, my = ev.pos
                # Detekcja kliknięcia w przycisk
                if BTN_Y0 <= my <= BTN_Y0 + BTN_H:
                    for i, (label, action_fn, _) in enumerate(BUTTONS):
                        bx = i * (BTN_W + 2) + 2
                        if bx <= mx <= bx + BTN_W:
                            try:
                                result = action_fn()
                                status_msg      = result
                                status_deadline = time.time() + 4.0
                            except Exception as e:
                                status_msg      = f'ERR: {e}'
                                status_deadline = time.time() + 3.0
                            rnd.flash_button(i)
                            break

        # --- Render ---
        screen.fill(C['bg'])
        d = data.snapshot()

        rnd.draw_header(d)
        rnd.draw_metrics(d)
        rnd.draw_network(d)
        rnd.draw_processes(d)
        rnd.draw_timeline(d)
        rnd.draw_buttons(BUTTONS)

        # Status message (wygasa po czasie)
        if time.time() < status_deadline:
            rnd.draw_statusbar(status_msg)
        else:
            rnd.draw_statusbar(None)

        pygame.display.flip()
        clock.tick(FPS_TARGET)

    # --- Cleanup ---
    data.stop()
    pygame.quit()
    sys.exit(0)


if __name__ == '__main__':
    main()
