"""One-time download; runtime never needs a CDN or an external service."""
from pathlib import Path
from urllib.request import urlopen

target = Path(__file__).resolve().parent.parent / "retailiq/static/vendor"
target.mkdir(parents=True, exist_ok=True)
assets = {
    "bootstrap.min.css": "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css",
    "bootstrap.bundle.min.js": "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js",
    "chart.umd.js": "https://cdn.jsdelivr.net/npm/chart.js@4.4.8/dist/chart.umd.js",
    "bootstrap.LICENSE": "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/LICENSE",
    "chart.LICENSE.md": "https://cdn.jsdelivr.net/npm/chart.js@4.4.8/LICENSE.md",
}
for name, url in assets.items():
    with urlopen(url, timeout=45) as response:
        data = response.read()
    (target / name).write_bytes(data)
    print(name, len(data), flush=True)
