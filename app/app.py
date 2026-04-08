import os
import socket
import psycopg2
import redis
from flask import Flask, jsonify

app = Flask(__name__)

# --- Conexiones ---

def get_db():
    return psycopg2.connect(
        host=os.environ["DB_HOST"],
        port=os.environ.get("DB_PORT", 5432),
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    )

def get_redis():
    return redis.Redis(
        host=os.environ["REDIS_HOST"],
        port=int(os.environ.get("REDIS_PORT", 6379)),
        decode_responses=True,
    )


# --- Endpoints ---

@app.route("/")
def index():
    r = get_redis()
    visitas = r.incr("visitas")
    return jsonify({
        "hostname": socket.gethostname(),
        "visitas": visitas,
        "mensaje": "Contador de visitas desde Redis",
    })


@app.route("/productos")
def productos():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, nombre, precio, stock FROM productos ORDER BY id;")
    filas = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify([
        {"id": f[0], "nombre": f[1], "precio": float(f[2]), "stock": f[3]}
        for f in filas
    ])


@app.route("/health")
def health():
    estado = {"status": "ok", "redis": "ok", "db": "ok"}

    try:
        r = get_redis()
        r.ping()
    except Exception as e:
        estado["redis"] = str(e)
        estado["status"] = "degraded"

    try:
        conn = get_db()
        conn.close()
    except Exception as e:
        estado["db"] = str(e)
        estado["status"] = "degraded"

    code = 200 if estado["status"] == "ok" else 503
    return jsonify(estado), code


if __name__ == "__main__":
    app.run()
