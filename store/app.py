import os
import psycopg
from flask import request
from common import app, serve

def connect():
    return psycopg.connect(host="db", user="postgres",
                           password=os.environ["DB_PASSWORD"], connect_timeout=3)

@app.route("/tickets", methods=["GET", "POST"])
def tickets():
    with connect() as conn:
        if request.method == "POST":
            row = conn.execute("INSERT INTO tickets(topic) VALUES (%s) RETURNING id",
                               (request.json["topic"],)).fetchone()
            return {"id": row[0]}, 201
        rows = conn.execute("SELECT id, topic FROM tickets ORDER BY id DESC LIMIT 8")
        return [{"id": i, "topic": t} for i, t in rows]

if __name__ == "__main__":
    with connect() as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS tickets(id serial PRIMARY KEY, topic varchar(60) NOT NULL)")
    serve()
