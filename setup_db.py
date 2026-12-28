import psycopg2

# Connect to the Docker database
conn = psycopg2.connect(
    host="localhost",
    database="quakepulse",
    user="admin",
    password="adminpassword",
    port="5432",
)
cursor = conn.cursor()

# Create the table
cursor.execute("""
    CREATE TABLE IF NOT EXISTS quake_events (
        event_id VARCHAR(50) PRIMARY KEY,
        magnitude FLOAT,
        location VARCHAR(255),
        event_time TIMESTAMP
    );
""")

conn.commit()
cursor.close()
conn.close()
print("Database table created successfully!")
