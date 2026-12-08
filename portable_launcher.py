"""Windows entry point for the self-contained NutriVision executable."""

import multiprocessing
import os
import socket
import threading
import time
import webbrowser

import uvicorn

from app.main import app


HOST = "127.0.0.1"


def available_port(start: int = 8000, attempts: int = 20) -> int:
    for port in range(start, start + attempts):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind((HOST, port))
                return port
            except OSError:
                continue
    raise RuntimeError("No available local port was found between 8000 and 8019.")


def open_when_ready(port: int) -> None:
    for _ in range(100):
        try:
            with socket.create_connection((HOST, port), timeout=0.2):
                webbrowser.open(f"http://{HOST}:{port}")
                return
        except OSError:
            time.sleep(0.1)


def main() -> None:
    port = available_port()
    url = f"http://{HOST}:{port}"
    print("NutriVision AI Portable", flush=True)
    print(f"Running at {url}", flush=True)
    print("Close this window or press Ctrl+C to stop the application.", flush=True)
    if os.getenv("NUTRIVISION_NO_BROWSER") != "1":
        threading.Thread(target=open_when_ready, args=(port,), daemon=True).start()
    uvicorn.run(app, host=HOST, port=port, log_level="warning")


if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
