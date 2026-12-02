"""Entry point for the Tangent backend: run `python main.py` to start the server.
Add `--with-app` to also start the Expo dev server for the phone app."""

import subprocess  # lets us start the Expo dev server as a child process
import sys  # gives us the command line arguments
from pathlib import Path  # builds file paths that work on every operating system

import uvicorn  # the web server that runs our FastAPI app

from app.settings import SERVER_HOST, SERVER_PORT, SERVER_WORKERS  # where and how the server listens

FRONTEND_FOLDER = Path(__file__).resolve().parent.parent / "frontend"  # tangent/frontend


def start_expo_dev_server() -> subprocess.Popen:
    """Start `npx expo start` inside the frontend folder and return the running process."""
    # A fixed command, no user input: safe. npx is found on PATH like in a terminal.
    return subprocess.Popen(["npx", "expo", "start"], cwd=FRONTEND_FOLDER)  # noqa: S603, S607


def main() -> None:
    """Start the backend, and the phone app dev server too if `--with-app` was given."""
    should_start_phone_app = "--with-app" in sys.argv  # did the user ask for the phone app too?
    expo_process = start_expo_dev_server() if should_start_phone_app else None  # start Expo first
    try:
        uvicorn.run("app.server:app", host=SERVER_HOST, port=SERVER_PORT, workers=SERVER_WORKERS,
                    proxy_headers=True, forwarded_allow_ips="*")  # real caller addresses behind Render's proxy; until Ctrl+C
    finally:
        if expo_process is not None:  # only clean up if we started Expo
            expo_process.terminate()  # ask Expo to stop when the backend stops
            expo_process.wait()  # wait until it has really exited


if __name__ == "__main__":
    main()  # only runs when started as `python main.py`, not when imported by tests
