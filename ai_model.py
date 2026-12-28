import psycopg2
import numpy as np
from sklearn.ensemble import IsolationForest
from psycopg2.extras import RealDictCursor


def run_ai_detection():
    print("Connecting to database...")
    conn = psycopg2.connect(
        host="localhost",
        database="quakepulse",
        user="admin",
        password="adminpassword",
        port="5432",
    )
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    # Fetch the data (we need magnitude and depth)
    cursor.execute(
        "SELECT event_id, magnitude, depth FROM quake_events WHERE depth IS NOT NULL;"
    )
    rows = cursor.fetchall()

    if len(rows) < 5:
        print("Not enough data to train the AI. Need at least 5 earthquakes.")
        return

    # Prepare the data (Magnitude and Depth)
    X = np.array([[row["magnitude"], row["depth"]] for row in rows])

    # Train the IsolationForest
    print("Training IsolationForest model...")
    model = IsolationForest(contamination=0.1, random_state=42)
    model.fit(X)

    # Get predictions and scores
    predictions = model.predict(X)
    scores = model.decision_function(X)

    # Update the database
    print("Saving AI results to database...")
    for i, row in enumerate(rows):
        event_id = row["event_id"]

        # THE FIX: Convert numpy float to standard Python float
        score = float(scores[i])

        is_anomaly = True if predictions[i] == -1 else False

        update_query = """
            UPDATE quake_events 
            SET anomaly_score = %s, is_anomaly = %s 
            WHERE event_id = %s;
        """
        cursor.execute(update_query, (score, is_anomaly, event_id))

    conn.commit()
    print("AI processing complete!")
    cursor.close()
    conn.close()


if __name__ == "__main__":
    run_ai_detection()
