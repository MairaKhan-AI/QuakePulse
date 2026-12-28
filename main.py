from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from fastapi import FastAPI, Response, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
import psycopg2
from psycopg2.extras import RealDictCursor
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import asyncio
import os

DB_HOST = os.getenv("DB_HOST", "localhost")

API_REQUESTS = Counter("quakepulse_api_requests_total", "Total API requests")

app = FastAPI()
active_connections = []


def get_db_connection():
    return psycopg2.connect(
        host=DB_HOST,
        database="quakepulse",
        user="admin",
        password="adminpassword",
        port="5432",
    )


@app.get("/quakes/recent")
def get_recent_quakes():
    API_REQUESTS.inc()
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute("""
        SELECT event_id, magnitude, location, depth, event_time, anomaly_score, is_anomaly
        FROM quake_events
        WHERE depth IS NOT NULL
        ORDER BY event_time DESC
        LIMIT 10;
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    active_connections.append(websocket)
    print(f"WebSocket client connected. Total: {len(active_connections)}")
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        if websocket in active_connections:
            active_connections.remove(websocket)
        print(f"WebSocket client disconnected. Total: {len(active_connections)}")


async def broadcast(message: str):
    print(f"Broadcasting to {len(active_connections)} clients: {message}")
    for ws in list(active_connections):
        try:
            await ws.send_text(message)
        except Exception:
            active_connections.remove(ws)


async def pg_listen_task():
    """Async background task that LISTENs on PostgreSQL, retrying until DB is ready."""
    loop = asyncio.get_running_loop()

    conn = None
    for attempt in range(15):
        try:
            conn = psycopg2.connect(
                host=DB_HOST,
                database="quakepulse",
                user="admin",
                password="adminpassword",
                port="5432",
            )
            print("Connected to DB for LISTEN.")
            break
        except psycopg2.OperationalError:
            print(f"DB not ready for LISTEN, retrying ({attempt + 1}/15)...")
            await asyncio.sleep(3)

    if conn is None:
        print("Could not connect to DB for LISTEN. Giving up.")
        return

    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cursor = conn.cursor()
    cursor.execute("LISTEN quake_batch;")
    print("PostgreSQL LISTEN started on channel quake_batch")

    def check_notifies():
        conn.poll()
        while conn.notifies:
            notify = conn.notifies.pop(0)
            payload = notify.payload or '{"source":"worker"}'
            print(f"NOTIFY received: {payload}")
            asyncio.create_task(broadcast(payload))

    loop.add_reader(conn.fileno(), check_notifies)

    try:
        while True:
            await asyncio.sleep(1)
    finally:
        loop.remove_reader(conn.fileno())
        cursor.close()
        conn.close()


@app.on_event("startup")
async def startup_event():
    asyncio.create_task(pg_listen_task())


HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>QuakePulse Live Dashboard</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 30px; background: #0f172a; color: #e2e8f0; }
        h1 { color: #facc15; }
        table { width: 100%; border-collapse: collapse; margin-top: 20px; }
        th, td { border: 1px solid #334155; padding: 8px; text-align: left; }
        th { background: #1e293b; }
        .anomaly { background: #7f1d1d; color: #fecaca; }
        #status { padding: 8px 14px; border-radius: 6px; display: inline-block; margin-bottom: 10px; }
        .live { background: #166534; color: #bbf7d0; }
        .offline { background: #7f1d1d; color: #fecaca; }
    </style>
</head>
<body>
    <h1>🌍 QuakePulse — Live Earthquakes</h1>
    <div id="status" class="offline">Connecting...</div>
    <p id="ticker">Loading...</p>
    <table>
        <thead>
            <tr><th>Time</th><th>Magnitude</th><th>Location</th><th>Depth (km)</th><th>Anomaly</th></tr>
        </thead>
        <tbody id="quakes-body"></tbody>
    </table>
<script>
const statusEl = document.getElementById("status");
const tickerEl = document.getElementById("ticker");
const tbody = document.getElementById("quakes-body");

async function loadQuakes() {
    const res = await fetch("/quakes/recent");
    const data = await res.json();
    tbody.innerHTML = "";
    let anomalyCount = 0;
    data.forEach(q => {
        if (q.is_anomaly) anomalyCount++;
        const row = document.createElement("tr");
        if (q.is_anomaly) row.className = "anomaly";
        row.innerHTML = `
            <td>${new Date(q.event_time).toLocaleString()}</td>
            <td>${q.magnitude}</td>
            <td>${q.location}</td>
            <td>${q.depth}</td>
            <td>${q.is_anomaly ? "🚨 YES" : "No"}</td>
        `;
        tbody.appendChild(row);
    });
    tickerEl.textContent = `${data.length} events shown, ${anomalyCount} flagged as unusual`;
}

const ws = new WebSocket("ws://" + location.host + "/ws");
ws.onopen = () => {
    statusEl.textContent = "🟢 Live (WebSocket connected)";
    statusEl.className = "live";
    loadQuakes();
};
ws.onclose = () => {
    statusEl.textContent = "🔴 Offline";
    statusEl.className = "offline";
};
ws.onmessage = (event) => {
    console.log("Push received:", event.data);
    loadQuakes();
};
</script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def dashboard():
    return HTML_PAGE
