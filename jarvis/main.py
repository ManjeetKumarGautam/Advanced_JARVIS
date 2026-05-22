"""
JARVIS Main Entry Point — Starts both the backend server and PyQt6 UI.

Can be run as:
  python -m jarvis.main          # Starts both backend + UI
  python -m jarvis.main --backend  # Backend only
  python -m jarvis.main --ui       # UI only
"""

from __future__ import annotations

import argparse
import asyncio
import multiprocessing
import sys
import os
import time

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def start_backend(host: str = "127.0.0.1", port: int = 8741) -> None:
    """Start the FastAPI backend server."""
    import uvicorn

    uvicorn.run(
        "jarvis.app:create_app",
        factory=True,
        host=host,
        port=port,
        reload=False,
        log_level="info",
        ws_ping_interval=30,
        ws_ping_timeout=30,
    )


def start_ui(backend_url: str = "http://127.0.0.1:8741") -> None:
    """Start the PyQt6 UI application."""
    try:
        from ui.app import run_ui
        run_ui(backend_url)
    except ImportError as e:
        print(f"UI dependencies not available: {e}")
        print("Install PyQt6: pip install PyQt6")
        sys.exit(1)


def main() -> None:
    """Main entry point for JARVIS."""
    parser = argparse.ArgumentParser(
        description="J.A.R.V.I.S. — AI Desktop Assistant",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
  Examples:
    python -m jarvis.main            # Start full application (backend + UI)
    python -m jarvis.main --backend  # Start backend server only
    python -m jarvis.main --ui       # Start UI only (backend must be running)
    python -m jarvis.main --port 9000  # Use custom port
        """,
    )
    parser.add_argument("--backend", action="store_true", help="Start backend only")
    parser.add_argument("--ui", action="store_true", help="Start UI only")
    parser.add_argument("--host", default="127.0.0.1", help="Backend host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8741, help="Backend port (default: 8741)")
    args = parser.parse_args()

    print(r"""
       ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗
       ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝
       ██║███████║██████╔╝██║   ██║██║███████╗
  ██   ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║
  ╚█████╔╝██║  ██║██║  ██║ ╚████╔╝ ██║███████║
   ╚════╝ ╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝
    Just A Rather Very Intelligent System v1.0.0
    """)

    backend_url = f"http://{args.host}:{args.port}"

    if args.backend:
        # Backend only mode
        print(f"Starting backend server on {backend_url}...")
        start_backend(args.host, args.port)

    elif args.ui:
        # UI only mode (assumes backend is already running)
        print(f"Starting UI (connecting to {backend_url})...")
        start_ui(backend_url)

    else:
        # Full mode: start backend in a separate process, then UI
        print(f"Starting JARVIS (backend on {backend_url})...")

        # Start backend in a separate process
        backend_process = multiprocessing.Process(
            target=start_backend,
            args=(args.host, args.port),
            daemon=True,
        )
        backend_process.start()

        # Give the backend time to start
        print("Initializing backend server...")
        time.sleep(3)

        # Check if backend started successfully
        if not backend_process.is_alive():
            print("ERROR: Backend failed to start. Check logs for details.")
            sys.exit(1)

        print("Backend online. Starting UI...")

        try:
            start_ui(backend_url)
        except KeyboardInterrupt:
            print("\nShutting down JARVIS...")
        finally:
            backend_process.terminate()
            backend_process.join(timeout=5)
            print("JARVIS offline. Goodbye, sir.")


if __name__ == "__main__":
    main()
