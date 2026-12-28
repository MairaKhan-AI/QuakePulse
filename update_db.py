import psycopg2

conn = psycopg2.connect(
    host="localhost",
    database="quakepulse",
    user="admin",
    password="adminpassword",
    port="5432",
)
cursor = conn.cursor()

cursor.execute("""
    ALTER TABLE quake_events 
    ADD COLUMN depth FLOAT,
    ADD COLUMN anomaly_score FLOAT,
    ADD COLUMN is_anomaly BOOLEAN;
""")

conn.commit()
cursor.close()
conn.close()
print("Database updated with AI columns!")
