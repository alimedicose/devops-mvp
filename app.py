import logging
import time

from flask import Flask, Response, g, jsonify, request
from prometheus_client import (CONTENT_TYPE_LATEST, Counter, Histogram,
                               generate_latest)

from version import APP_VERSION

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("mvp")

app = Flask(__name__)

REQUESTS = Counter("http_requests_total", "Total HTTP requests",
                   ["method", "path", "status"])
LATENCY = Histogram("http_request_duration_seconds", "Request latency",
                    ["path"],
                    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5))

TASKS = []  # in-memory demo data; replace with your Phase-1 product logic


@app.before_request
def start_timer():
    g.start = time.time()


@app.after_request
def record(resp):
    path = request.url_rule.rule if request.url_rule else "unmatched"
    if path != "/metrics":
        REQUESTS.labels(request.method, path, resp.status_code).inc()
        LATENCY.labels(path).observe(time.time() - g.start)
        log.info("%s %s -> %s", request.method, request.path, resp.status_code)
    return resp


@app.get("/")
def index():
    items = "".join(f"<li>{t}</li>" for t in TASKS) or "<li>No items yet</li>"
    return f"""<!doctype html><html><head><title>My MVP</title></head>
<body style="font-family:sans-serif;max-width:600px;margin:40px auto">
<h1>My Product MVP</h1>
<p>Replace this with your Phase-1 product idea.</p>
<ul>{items}</ul>
<footer style="margin-top:40px;color:#666">App Version: {APP_VERSION}</footer>
</body></html>"""


@app.get("/health")
def health():
    return jsonify(status="ok", version=f"App Version: {APP_VERSION}")


@app.get("/api/items")
def list_items():
    return jsonify(TASKS)


@app.post("/api/items")
def add_item():
    data = request.get_json(silent=True) or {}
    if not data.get("name"):
        return jsonify(error="name required"), 400
    TASKS.append(data["name"])
    return jsonify(data), 201


@app.get("/fail")
def fail():
    """Generates a 500 on purpose to test the 5xx alert."""
    return jsonify(error="intentional failure"), 500


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
