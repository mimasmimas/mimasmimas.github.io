#!/usr/bin/env python3
"""Servidor local para o site NOVA 1.8.9.

Uso:
    python servir.py                 # http://127.0.0.1:8090
    python servir.py --port 9000
    python servir.py --host 0.0.0.0  # acessível na rede local
    python servir.py --abrir         # abre o navegador
"""
import argparse
import functools
import http.server
import socketserver
import webbrowser
from pathlib import Path

RAIZ = Path(__file__).resolve().parent


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".html": "text/html; charset=utf-8",
        ".css": "text/css; charset=utf-8",
        ".js": "application/javascript; charset=utf-8",
        ".svg": "image/svg+xml",
        ".json": "application/json; charset=utf-8",
        ".txt": "text/plain; charset=utf-8",
        ".md": "text/markdown; charset=utf-8",
    }

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        super().end_headers()

    def log_message(self, formato, *args):
        print("  %s - %s" % (self.address_string(), formato % args))


def main():
    parser = argparse.ArgumentParser(description="Servidor local do site NOVA 1.8.9")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8090)
    parser.add_argument("--abrir", action="store_true")
    args = parser.parse_args()

    handler = functools.partial(Handler, directory=str(RAIZ))
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer((args.host, args.port), handler) as httpd:
        url = f"http://{'127.0.0.1' if args.host in ('0.0.0.0', '::') else args.host}:{args.port}/"
        print(f"Servindo {RAIZ}")
        print(f"Abra: {url}")
        print("Ctrl+C para parar.")
        if args.abrir:
            webbrowser.open(url)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServidor encerrado.")


if __name__ == "__main__":
    main()
