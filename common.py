import time
from flask import Flask, g
from prometheus_client import Histogram, generate_latest

app = Flask(__name__)
duration = Histogram("cq_http_seconds", "Service request time")

@app.before_request
def before():
    g.start = time.monotonic()

@app.after_request
def after(response):
    from flask import request
    if request.path not in ("/metrics", "/health"):
        duration.observe(time.monotonic() - g.start)
    return response

@app.get("/health")
def health():
    return "ok"

@app.get("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": "text/plain; version=0.0.4"}

def serve():
    app.run(host="0.0.0.0", port=8000)
