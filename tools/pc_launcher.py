"""Abre o SHADOW OPS como APLICATIVO de PC (janela própria, sem barra de navegador).

Como funciona:
  1. sobe o servidor local sem cache numa porta livre (só em 127.0.0.1);
  2. abre o Chrome/Edge em modo --app, com um perfil separado do navegador normal;
  3. quando a janela do jogo é fechada, o servidor é encerrado junto.

É chamado pelo atalho da área de trabalho através do pythonw.exe, então não
aparece janela de console. O log fica em %LOCALAPPDATA%\\SHADOW-OPS\\launcher.log.
"""
from __future__ import annotations

import ctypes
import os
import socket
import subprocess
import sys
import threading
import time
import traceback
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)
sys.path.insert(0, str(ROOT / 'tools'))

APP_NAME = 'SHADOW-OPS'
WINDOW_TITLE = 'SHADOW OPS - Tático em 3ª pessoa'
LOG_DIR = Path(os.environ.get('LOCALAPPDATA') or Path.home()) / APP_NAME
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG = LOG_DIR / 'launcher.log'
PROFILE = LOG_DIR / 'browser-profile'


def log(msg):
    try:
        with open(LOG, 'a', encoding='utf-8') as f:
            f.write(time.strftime('[%Y-%m-%d %H:%M:%S] ') + str(msg) + '\n')
    except Exception:
        pass


def alert(msg, title='SHADOW OPS'):
    try:
        ctypes.windll.user32.MessageBoxW(None, msg, title, 0x10)
    except Exception:
        pass


def free_port():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(('127.0.0.1', 0))
    port = s.getsockname()[1]
    s.close()
    return port


def wait_port(port, timeout=10):
    end = time.time() + timeout
    while time.time() < end:
        try:
            with socket.create_connection(('127.0.0.1', port), timeout=.25):
                return True
        except OSError:
            time.sleep(.08)
    return False


def find_browser():
    """Chrome primeiro (melhor suporte a --app), Edge como reserva."""
    pf = os.environ.get('ProgramFiles', r'C:\Program Files')
    pf86 = os.environ.get('ProgramFiles(x86)', r'C:\Program Files (x86)')
    local = os.environ.get('LOCALAPPDATA', '')
    candidates = [
        Path(pf) / 'Google/Chrome/Application/chrome.exe',
        Path(pf86) / 'Google/Chrome/Application/chrome.exe',
        Path(local) / 'Google/Chrome/Application/chrome.exe',
        Path(pf86) / 'Microsoft/Edge/Application/msedge.exe',
        Path(pf) / 'Microsoft/Edge/Application/msedge.exe',
        Path(local) / 'Microsoft/Edge/Application/msedge.exe',
    ]
    for c in candidates:
        if c.is_file():
            return str(c)
    return None


def single_instance():
    """Impede dois servidores/janelas ao clicar duas vezes no atalho."""
    kernel32 = ctypes.windll.kernel32
    handle = kernel32.CreateMutexW(None, False, 'Local\\ShadowOpsPcApp')
    already = kernel32.GetLastError() == 183   # ERROR_ALREADY_EXISTS
    return handle, already


def focus_existing():
    """Se o jogo já está aberto, traz a janela para a frente em vez de abrir outra."""
    try:
        u32 = ctypes.windll.user32
        hwnd = u32.FindWindowW(None, WINDOW_TITLE)
        if hwnd:
            u32.ShowWindow(hwnd, 9)          # SW_RESTORE
            u32.SetForegroundWindow(hwnd)
    except Exception:
        pass


def start_server(port):
    from server import H   # tools/server.py (o import já entra na pasta do jogo)
    import socketserver

    class Server(socketserver.ThreadingTCPServer):
        allow_reuse_address = True
        daemon_threads = True
        request_queue_size = 128

    srv = Server(('127.0.0.1', port), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def main():
    if not (ROOT / 'index.html').is_file():
        alert('Não encontrei o index.html do jogo em:\n' + str(ROOT))
        return 1

    # modo de teste (usado pelo QA): sobe o servidor, confere a página e sai
    if '--check' in sys.argv:
        import urllib.request
        port = free_port()
        srv = start_server(port)
        ok = wait_port(port)
        body = b''
        try:
            body = urllib.request.urlopen(f'http://127.0.0.1:{port}/', timeout=8).read(4096)
        except Exception as e:
            log('check: falha ao ler a página: ' + repr(e))
        srv.shutdown(); srv.server_close()
        good = ok and b'<html' in body.lower()
        print(('CHECK OK ' if good else 'CHECK FALHOU ') + f'http://127.0.0.1:{port}/')
        return 0 if good else 1

    handle, already = single_instance()
    if already:
        log('Já existe uma janela do jogo aberta; apenas trazendo para a frente.')
        focus_existing()
        return 0

    srv = None
    try:
        port = free_port()
        srv = start_server(port)
        if not wait_port(port):
            raise RuntimeError('O servidor local não respondeu na porta ' + str(port))

        url = f'http://127.0.0.1:{port}/'
        log('servidor pronto em ' + url)

        exe = find_browser()
        if exe:
            args = [
                exe,
                f'--app={url}',
                f'--user-data-dir={PROFILE}',
                '--no-first-run',
                '--no-default-browser-check',
                '--disable-background-mode',
                '--disable-session-crashed-bubble',
                '--hide-crash-restore-bubble',
                '--noerrdialogs',
                '--autoplay-policy=no-user-gesture-required',
                '--disable-features=Translate,ChromeWhatsNewUI,SigninPromo',
                '--start-maximized',
                '--window-size=1600,900',
            ]
            log('abrindo janela do aplicativo: ' + exe)
            proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            proc.wait()
            log(f'janela fechada (código {proc.returncode})')
        else:
            # reserva: navegador padrão (perde o modo janela, mas o jogo abre)
            log('Chrome/Edge não encontrado; abrindo no navegador padrão.')
            webbrowser.open(url)
            while True:
                time.sleep(3600)
    except Exception:
        log('ERRO\n' + traceback.format_exc())
        alert('Não foi possível abrir o SHADOW OPS.\n\nDetalhes em:\n' + str(LOG))
        return 1
    finally:
        if srv:
            try:
                srv.shutdown(); srv.server_close()
            except Exception:
                pass
        log('servidor encerrado')
    return 0


if __name__ == '__main__':
    sys.exit(main())
