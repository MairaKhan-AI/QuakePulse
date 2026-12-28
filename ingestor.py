import requests
import psycopg2
from datetime import datetime, date
import json
import os
from apscheduler.schedulers.blocking import BlockingScheduler

# ---------------- CONFIG ----------------
DB_HOST = os.getenv("DB_HOST", "localhost")

# API #1: USGS Rolling Feed (recommended for polling)
ROLLING_URL = (
    "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_day.geojson"
)

# API #2: USGS FDSN Query API (filtered search)
QUERY_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&minmagnitude=4.5&limit=5"

DB_CONFIG = dict(
    host=DB_HOST,
    database="quakepulse",
    user="admin",
    password="adminpassword",
    port="5432",
)


def save_raw(data, source_name, today):
    """Save raw JSON untouched in staging/raw/YYYY-MM-DD/."""
    staging_dir = os.path.join("staging", "raw", today)
    os.makedirs(staging_dir, exist_ok=True)
    filepath = os.path.join(staging_dir, f"{source_name}_{today}.geojson")
    with open(filepath, "w") as f:
        json.dump(data, f)
    print(f"[STAGING] Saved raw response -> {filepath}")
    return filepath


def save_events_to_db(features, source_label):
    """Idempotent insert into PostgreSQL."""
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    inserted = 0
    for quake in features:
        try:
            event_id = quake["id"]
            mag = quake["properties"].get("mag")
            place = quake["properties"].get("place")
            time_ms = quake["properties"].get("time")
            event_time = datetime.fromtimestamp(time_ms / 1000.0) if time_ms else None
            depth = quake["geometry"]["coordinates"][2]

            if mag is None or event_time is None:
                continue

            cursor.execute(
                """
                INSERT INTO quake_events (event_id, magnitude, location, event_time, depth)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (event_id) DO UPDATE SET
                    magnitude = EXCLUDED.magnitude,
                    location = EXCLUDED.location,
                    depth = EXCLUDED.depth;
                """,
                (event_id, mag, place, event_time, depth),
            )
            inserted += 1
        except Exception as e:
            print(f"[SKIP] {e}")

    conn.commit()
    cursor.close()
    conn.close()
    print(f"[DB] {source_label}: {inserted} events upserted")


def fetch_and_save_earthquakes():
    print("\n" + "=" * 50)
    print(f"RUN at {datetime.now().isoformat()}")
    print("=" * 50)

    today = date.today().isoformat()

    # ---------- API #1: USGS Rolling Feed ----------
    try:
        resp = requests.get(ROLLING_URL, timeout=15)
        if resp.status_code == 200:
            data = resp.json()
            save_raw(data, "usgs_rolling", today)
            features = data.get("features", [])
            print(f"[API #1] Rolling feed returned {len(features)} events")
            save_events_to_db(features, "API #1 Rolling Feed")
        else:
            print(f"[API #1] Failed: {resp.status_code}")
    except Exception as e:
        print(f"[API #1] Exception: {e}")

    # ---------- API #2: USGS FDSN Query API ----------
    try:
        resp2 = requests.get(QUERY_URL, timeout=15)
        if resp2.status_code == 200:
            data2 = resp2.json()
            save_raw(data2, "usgs_query", today)
            features2 = data2.get("features", [])
            print(f"[API #2] Query API returned {len(features2)} events")
            save_events_to_db(features2, "API #2 Query API")
        else:
            print(f"[API #2] Failed: {resp2.status_code}")
    except Exception as e:
        print(f"[API #2] Exception: {e}")

    print("Done. Waiting for next tick...\n")


if __name__ == "__main__":
    print("Starting QuakePulse ingestor with APScheduler (every 5 min)...")
    scheduler = BlockingScheduler()
    scheduler.add_job(fetch_and_save_earthquakes, "interval", minutes=5)

    # Run once immediately
    fetch_and_save_earthquakes()

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        pass
