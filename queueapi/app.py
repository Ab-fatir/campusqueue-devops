import requests
from flask import request
from common import app, serve

URL = "http://store:8000/tickets"

@app.route("/tickets", methods=["GET", "POST"])
def tickets():
    payload = None
    if request.method == "POST":
        topic = request.json.get("topic")
        if not isinstance(topic, str) or not 1 <= len(topic.strip()) <= 60:
            return {"error": "Enter a topic of 1 to 60 characters."}, 400
        payload = {"topic": topic.strip()}
    result = requests.request(request.method, URL, json=payload, timeout=4)
    result.raise_for_status()
    return result.json(), result.status_code

if __name__ == "__main__":
    serve()
