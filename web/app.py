"""Entry point for the RetailIQ · DemandCast v3.0_clean WSGI server."""
from pathlib import Path
import os
import sys

WEB_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = WEB_ROOT.parent
if str(WEB_ROOT) not in sys.path:
    sys.path.insert(0, str(WEB_ROOT))

from retailiq import create_app  # noqa: E402

app = create_app()

if __name__ == "__main__":
    from waitress import serve

    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "5000"))
    print(f"RetailIQ · DemandCast v3.0_clean → http://{host}:{port}", flush=True)
    serve(app, host=host, port=port, threads=4)
