#!/usr/bin/env python3
"""Serve Sidereal from this folder on 127.0.0.1 and open it in the browser.

Sidereal runs straight from the file, so this launcher is optional. Use it when
a browser restricts WebGPU, IndexedDB or same-origin messaging on file:// pages.

    python3 serve.py            # free port chosen automatically
    python3 serve.py 8080       # fixed port
    python3 serve.py --no-open  # do not open a browser tab

The server is read-only, answers only on this computer, and makes no outside
connections. It does not connect Sidereal to any database or model.
"""
import argparse
import functools
import http.server
import pathlib
import threading
import webbrowser

ROOT = pathlib.Path(__file__).resolve().parent


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        super().end_headers()

    def log_message(self, fmt, *args):  # keep the terminal quiet
        pass


def main():
    parser = argparse.ArgumentParser(description="Serve Sidereal on 127.0.0.1.")
    parser.add_argument("port", nargs="?", type=int, default=0,
                        help="port to listen on (default: any free port)")
    parser.add_argument("--no-open", action="store_true",
                        help="do not open a browser tab")
    args = parser.parse_args()

    handler = functools.partial(Handler, directory=str(ROOT))
    try:
        server = http.server.ThreadingHTTPServer(("127.0.0.1", args.port), handler)
    except OSError as error:
        raise SystemExit(f"Could not listen on port {args.port}: {error.strerror}")

    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print(f"Sidereal is at {url}  (Ctrl+C to stop)")
    if not args.no_open:
        threading.Timer(0.4, webbrowser.open, args=(url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
