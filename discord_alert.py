import psycopg2
import requests
from psycopg2.extras import RealDictCursor

# PASTE YOUR WEBHOOK URL HERE
DISCORD_WEBHOOK_URL = "https://discord.com/api/webhooks/1581693849758212228/nIjm725UvPuyrAeHpLFeRqo_ddudjhnFxJOupijP4gFHvFlmbS4ik5r7TqgNGTkGBLix"


def send_alerts():
    print("Checking for anomalies...")
    conn = psycopg2.connect(
        host="localhost",
        database="quakepulse",
        user="admin",
        password="adminpassword",
        port="5432",
    )
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    # Find anomalies that we haven't alerted on yet (we can use anomaly_score < 0 as a filter)
    cursor.execute("""
        SELECT event_id, magnitude, location, depth 
        FROM quake_events 
        WHERE is_anomaly = True;
    """)
    anomalies = cursor.fetchall()

    if not anomalies:
        print("No anomalies found to alert.")
        return

    for quake in anomalies:
        # Create a nice message
        message = {
            "content": f"🚨 **ANOMALY DETECTED** 🚨\n"
            f"**Location:** {quake['location']}\n"
            f"**Magnitude:** {quake['magnitude']}\n"
            f"**Depth:** {quake['depth']} km\n"
            f"**Event ID:** {quake['event_id']}"
        }

        # Send to Discord
        response = requests.post(DISCORD_WEBHOOK_URL, json=message)

        if response.status_code == 204:
            print(f"Alert sent to Discord for {quake['event_id']}!")
        else:
            print(f"Failed to send alert: {response.status_code}")

    cursor.close()
    conn.close()


if __name__ == "__main__":
    send_alerts()
