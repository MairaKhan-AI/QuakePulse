CREATE TABLE IF NOT EXISTS quake_events (
    event_id VARCHAR(50) PRIMARY KEY,
    magnitude FLOAT,
    location VARCHAR(255),
    event_time TIMESTAMP,
    depth FLOAT,
    anomaly_score FLOAT,
    is_anomaly BOOLEAN
);