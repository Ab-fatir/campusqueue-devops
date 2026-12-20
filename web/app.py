import os
import requests
from flask import request, render_template_string, redirect
from common import app, serve

URL = "http://queueapi:8000/tickets"
PAGE = """
<title>CampusQueue</title>
<style>
body{background:#eef3f5;color:#163447;margin:6% auto;width:75%;font:19px Arial}
main{background:white;border-top:6px solid #107665;padding:38px}
h1{font: bold 44px Georgia;margin:16px 0}small{letter-spacing:3px;color:#107665}
input,button{font:inherit;padding:13px;border:1px solid #749594}
input{width:64%}button{background:#106958;color:white;cursor:pointer}
p{padding:12px;background:#eef6f4}b{margin-right:25px;color:#106958}
</style>
<main><small>STUDENT SERVICES / HELP DESK / {{ release }}</small><h1>CampusQueue</h1>
<form method="post"><input required name="topic" maxlength="60" placeholder="What do you need help with?">
<button>Join queue</button></form>
{% if error %}<strong>{{error}}</strong>{% endif %}
<h3>Recent tickets</h3>
{% for t in items %}<p><b>#{{ t.id }}</b>{{ t.topic }}</p>{% else %}No tickets yet.{% endfor %}
</main>"""

@app.route("/", methods=["GET", "POST"])
def index():
    error = ""
    if request.method == "POST":
        result = requests.post(URL, json={"topic": request.form["topic"]}, timeout=6)
        if result.status_code == 201:
            return redirect("/", 303)
        if result.status_code != 400:
            result.raise_for_status()
        error = result.json()["error"]
    result = requests.get(URL, timeout=6)
    result.raise_for_status()
    return render_template_string(PAGE, items=result.json(), error=error,
                                  release=os.getenv("RELEASE", "v1"))

if __name__ == "__main__":
    serve()
