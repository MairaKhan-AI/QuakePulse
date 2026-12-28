import requests
import psycopg2
from datetime import datetime

# The URL for the USGS rolling feed (Earthquakes in the last day, magnitude 4.5+)
URL = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_day.geojson"


def fetch_and_save_earthquakes():
    print("Fetching data from USGS...")

    # 1. Go to the URL and get the data
    response = requests.get(URL)

    # 2. Check if the website actually gave us data (Status 200 means OK)
    if response.status_code == 200:
        data = response.json()
        earthquakes = data["features"]
        print(f"Found {len(earthquakes)} earthquakes. Saving to database...")

        # 3. Connect to the PostgreSQL database running in Docker
        conn = psycopg2.connect(
            host="localhost",
            database="quakepulse",
            user="admin",
            password="adminpassword",
            port="5432",
        )
        cursor = conn.cursor()

        # 4. Loop through every earthquake found
        for quake in earthquakes:
            event_id = quake["id"]
            mag = quake["properties"]["mag"]
            place = quake["properties"]["place"]

            # Convert the timestamp from milliseconds to a readable format
            time_ms = quake["properties"]["time"]
            event_time = datetime.fromtimestamp(time_ms / 1000.0)

            # --- NEW AI FEATURE: EXTRACTING DEPTH ---
            # In GeoJSON, coordinates are stored as: [Longitude, Latitude, Depth]
            # Index [0] is Longitude, [1] is Latitude, and [2] is Depth in kilometers.
            depth = quake["geometry"]["coordinates"][2]

            # 5. The Idempotency SQL Query
            # We insert all the data. If the event_id already exists, we update the values.
            query = """
                INSERT INTO quake_events (event_id, magnitude, location, event_time, depth)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (event_id) 
                DO UPDATE SET 
                    magnitude = EXCLUDED.magnitude,
                    location = EXCLUDED.location,
                    depth = EXCLUDED.depth;
            """
            # Execute the query with the variables (the %s gets replaced by the tuple at the end)
            cursor.execute(query, (event_id, mag, place, event_time, depth))

        # 6. Save the changes and close the connection
        conn.commit()
        cursor.close()
        conn.close()
        print("All earthquakes saved successfully with depth!")


from apscheduler.schedulers.blocking import BlockingScheduler

if __name__ == "__main__":
    print("Starting the QuakePulse scheduled ingestor...")

    # Create the scheduler
    scheduler = BlockingScheduler()

    # Schedule the job to run every 5 minutes
    scheduler.add_job(fetch_and_save_earthquakes, "interval", minutes=5)

    # Run it once immediately so we don't have to wait 5 minutes
    fetch_and_save_earthquakes()

    try:
        # This keeps the script running forever in the background
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        pass
