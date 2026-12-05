"""Notes API: small Flask service backed by PostgreSQL, with Prometheus metrics."""
import os
import time

import psycopg
from flask import Flask, Response, g, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from psycopg.rows import dict_row

app = Flask(__name__)

REQUESTS = Counter(
    "http_requests_total", "Total HTTP requests", ["method", "endpoint", "status"]
)
LATENCY = Histogram(
    "http_request_duration_seconds", "HTTP request latency in seconds", ["endpoint"]
)


def get_conn():
    # DATABASE_URL is injected via environment; never hard-coded.
    return psycopg.connect(
        os.environ["DATABASE_URL"], row_factory=dict_row, connect_timeout=3
    )


@app.before_request
def start_timer():
    g.start = time.perf_counter()


@app.after_request
def record_metrics(resp):
    endpoint = request.url_rule.rule if request.url_rule else "unmatched"
    if hasattr(g, "start"):
        LATENCY.labels(endpoint).observe(time.perf_counter() - g.start)
    REQUESTS.labels(request.method, endpoint, resp.status_code).inc()
    return resp


@app.get("/")
def index():
    return jsonify(service="notes-api", status="ok", endpoints=["/notes", "/health", "/ready", "/metrics"])


@app.get("/health")
def health():
    """Liveness: the process is up. Does not touch the database."""
    return jsonify(status="ok")


@app.get("/ready")
def ready():
    """Readiness: the database is reachable."""
    try:
        with get_conn() as conn:
            conn.execute("SELECT 1")
        return jsonify(status="ready")
    except psycopg.Error:
        return jsonify(status="database unavailable"), 503


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


@app.get("/notes")
def list_notes():
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, title, body, created_at FROM notes ORDER BY id DESC LIMIT 100"
        ).fetchall()
    return jsonify(rows)


@app.post("/notes")
def create_note():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title or len(title) > 200:
        return jsonify(error="title is required and must be at most 200 characters"), 400
    with get_conn() as conn:
        # Parameterised query: user input is never concatenated into SQL.
        row = conn.execute(
            "INSERT INTO notes (title, body) VALUES (%s, %s) "
            "RETURNING id, title, body, created_at",
            (title, data.get("body", "")),
        ).fetchone()
    return jsonify(row), 201


@app.get("/notes/<int:note_id>")
def get_note(note_id):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT id, title, body, created_at FROM notes WHERE id = %s", (note_id,)
        ).fetchone()
    if row is None:
        return jsonify(error="not found"), 404
    return jsonify(row)


@app.delete("/notes/<int:note_id>")
def delete_note(note_id):
    with get_conn() as conn:
        deleted = conn.execute(
            "DELETE FROM notes WHERE id = %s", (note_id,)
        ).rowcount
    if not deleted:
        return jsonify(error="not found"), 404
    return "", 204
