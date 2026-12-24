import os
import socket
import sys
import threading
import webbrowser

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import uvicorn

from app import app

if __name__ == "__main__":
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        url = f"http://127.0.0.1:{port}/"
        print("Finance Studio at", url, "  •  Ctrl+C to stop")
        sock.listen(128)
        if "--no-browser" not in sys.argv:
            threading.Timer(1, webbrowser.open, args=(url,)).start()
        uvicorn.Server(uvicorn.Config(app, log_level="warning")).run(sockets=[sock])
