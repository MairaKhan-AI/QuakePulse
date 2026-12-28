# 🌍 QuakePulse: Real-Time Earthquake Alert & Anomaly Pipeline

**Project Status:** Complete — Final Submission

QuakePulse is a fault-tolerant, real-time earthquake data pipeline that collects live data from the **USGS Earthquake Catalog**, processes batches through RabbitMQ workers, detects anomalies using unsupervised machine learning, stores records idempotently in PostgreSQL, and streams updates to live dashboards.

**Repository:** [https://github.com/MairaKhan-AI/QuakePulse](https://github.com/MairaKhan-AI/QuakePulse)

---

## 📖 Problem Statement

Earthquake monitoring systems often experience several problems:

- **API failures / rate limits:** Dashboards may display outdated earthquake information.
- **Worker crashes:** In-flight batches may be lost during processing.
- **Invalid data:** Corrupted records can interrupt pipeline execution.
- **Limited monitoring:** Operators may not immediately know when unusual events occur.

QuakePulse addresses these challenges through three important principles:

1. **Fault Tolerance:** RabbitMQ acknowledgments and Dead Letter Queue handling.
2. **Idempotency:** PostgreSQL upserts prevent duplicate earthquake records.
3. **Observability:** Prometheus and Grafana monitor pipeline health and performance.

The system also uses machine learning to identify statistically unusual earthquake events and generate real-time alerts.

---

## 🖥️ Two Dashboards Delivered

| # | Dashboard | Purpose | URL | Screenshot |
|---|---|---|---|---|
| **Dashboard 1** | **Grafana — Pipeline Health** | API requests, request rate and target health | `http://localhost:3000` | `ScreenShots/grafana_dashboard.png` |
| **Dashboard 2** | **WebSocket — Live Earthquakes** | Live earthquake monitoring with automatic updates | `http://localhost:8000/` | `ScreenShots/live_dashboard.png` |

Both dashboards run simultaneously under `docker compose up -d --build`.

---

## 🏗️ System Architecture

The following diagram illustrates the complete data processing pipeline:

```text
                  USGS EARTHQUAKE APIs
                  (Two GeoJSON Sources)
                           |
                           v
                      APScheduler
                     (Every 5 min)
                           |
                           v
                        INGESTOR
                      (ingestor.py)
                           |
                           v
                   RAW DATA STAGING
                    (GeoJSON Files)
                           |
                           v
                    CSV INBOX / BATCHES
                           |
                           v
                        RABBITMQ
                       (quakes.raw)
                           |
                 +---------+---------+
                 |                   |
                 v                   v
               WORKER           DEAD LETTER
             (worker.py)        QUEUE (DLQ)
                 |
                 v
           DATA VALIDATION
                 |
                 v
             POSTGRESQL
           (quake_events)
                 |
       +---------+----------+-------------+
       |                    |             |
       v                    v             v
    AI MODEL             FASTAPI      PROMETHEUS
 IsolationForest        main.py       Metrics
       |                    |             |
       v                    v             v
  ANOMALY SCORE         WEBSOCKET      GRAFANA
       |                    |
       v                    v
 DISCORD ALERT        LIVE DASHBOARD
```

### Data Processing Workflow

1. `ingestor.py` retrieves earthquake information from two USGS API endpoints.
2. APScheduler automatically triggers data collection every five minutes.
3. Raw API responses are saved as GeoJSON files in the date-based staging directory.
4. Earthquake records are prepared as CSV batches.
5. `queue_producer.py` publishes batches to RabbitMQ through the `quakes.raw` queue.
6. `worker.py` consumes, validates and processes incoming records.
7. Invalid messages are rejected and routed to the `quakes.dead` Dead Letter Queue.
8. Valid records are stored in PostgreSQL using idempotent database operations.
9. `ai_model.py` performs Isolation Forest anomaly detection.
10. `discord_alert.py` sends webhook notifications when anomalies are detected.
11. `main.py` listens for PostgreSQL notifications and pushes updates through WebSockets.
12. Prometheus collects application metrics, which are visualized in Grafana.

---

## 🛠️ Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Data Source | USGS Earthquake Catalog API | Live earthquake data collection |
| Programming Language | Python | Backend and pipeline development |
| Database | PostgreSQL | Persistent and idempotent data storage |
| Message Broker | RabbitMQ 3-management | Message queuing and fault tolerance |
| Backend / API | FastAPI, Uvicorn | REST API and WebSocket communication |
| Scheduling | APScheduler | Automated earthquake data collection |
| Machine Learning | Scikit-learn, Isolation Forest | Unsupervised anomaly detection |
| Numerical Processing | NumPy | Numerical data operations |
| Alerting | Discord Webhooks | Real-time anomaly notifications |
| Monitoring | Prometheus | Application metrics collection |
| Visualization | Grafana | Pipeline health monitoring |
| Containerization | Docker, Docker Compose | Service isolation and orchestration |
| API Testing | Postman | REST endpoint verification |

---

## 📂 Project Structure

```text
QuakePulse/
│
├── ScreenShots/
│   ├── discord_alert.png
│   ├── docker_compose_ps.png
│   ├── grafana_dashboard.png
│   ├── live_dashboard.png
│   ├── postman_output.png
│   ├── postman_second_api.png
│   ├── prometheus_targets.png
│   ├── rabbitmq_dlq.png
│   └── staging.png
│
├── staging/
│   └── raw/
│       └── 2026-12-28/
│           ├── usgs_query_2026-12-28.geojson
│           └── usgs_rolling_2026-12-28.geojson
│
├── csv_inbox/
│   ├── good_quakes.csv
│   └── bad_quakes.csv
│
├── compose.yaml
├── init.sql
├── prometheus.yml
├── Dockerfile.api
├── Dockerfile.worker
├── requirements.txt
│
├── ingestor.py
├── setup_db.py
├── update_db.py
├── ai_model.py
├── main.py
├── worker.py
├── queue_producer.py
├── load_test.py
├── discord_alert.py
│
└── README.md
```

### File Responsibilities

| File / Folder | Description |
|---|---|
| `compose.yaml` | Defines and orchestrates Docker services |
| `init.sql` | Initializes the PostgreSQL database schema |
| `prometheus.yml` | Prometheus monitoring configuration |
| `Dockerfile.api` | Builds the FastAPI container |
| `Dockerfile.worker` | Builds the RabbitMQ worker container |
| `requirements.txt` | Lists Python dependencies |
| `ingestor.py` | Retrieves earthquake data from two USGS API endpoints |
| `setup_db.py` | Creates initial database tables |
| `update_db.py` | Updates database schema for AI fields |
| `ai_model.py` | Performs Isolation Forest anomaly detection |
| `main.py` | Runs FastAPI, REST endpoints and WebSocket server |
| `worker.py` | Consumes, validates and processes RabbitMQ messages |
| `queue_producer.py` | Publishes CSV batches to RabbitMQ |
| `load_test.py` | Tests message processing under a 1,000-message burst |
| `discord_alert.py` | Sends anomaly notifications through Discord |
| `csv_inbox/` | Contains sample valid and invalid CSV batches |
| `staging/` | Stores raw GeoJSON API responses by date for replay and audit |
| `ScreenShots/` | Contains project verification screenshots |
| `ScreenShots/postman_second_api.png` | Postman proof for the FDSN Query API |
| `ScreenShots/staging.png` | Proof of staged raw GeoJSON files |

---

## 🚀 How to Run the Project

### Prerequisites

Make sure the following software is installed:

- Python 3.9 or later
- Docker Desktop
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/MairaKhan-AI/QuakePulse.git
cd QuakePulse
```

### 2. Start the Complete System

Run the following command from the project directory:

```bash
docker compose up -d --build
```

This builds and starts the Docker services.

### 3. Verify Running Containers

```bash
docker compose ps
```

The expected services are:

- PostgreSQL
- RabbitMQ
- FastAPI
- Worker
- Prometheus
- Grafana

All six services should be running.

### 4. Access the Services

| Service | URL / Port | Default Credentials |
|---|---|---|
| Live Earthquake Dashboard | http://localhost:8000/ | None |
| REST API | http://localhost:8000/quakes/recent | None |
| Prometheus Metrics | http://localhost:8000/metrics | None |
| Prometheus UI | http://localhost:9090 | None |
| Grafana | http://localhost:3000 | admin / admin |
| RabbitMQ Management | http://localhost:15672 | guest / guest |
| PostgreSQL | localhost:5432 | admin / adminpassword |

**Note:** These are the stated local development defaults. Actual credentials depend on the configuration in `compose.yaml`.

---

## 🧪 Verification & Proof of Concept

The following screenshots demonstrate the main functionality of QuakePulse.

### 1. Docker Compose — Service Startup

All six Docker services start through a single Docker Compose command.

![Docker Compose Services](ScreenShots/docker_compose_ps.png)

### 2. Live WebSocket Earthquake Dashboard

Displays earthquake records and automatically receives database updates through PostgreSQL NOTIFY/LISTEN and FastAPI WebSockets.

![Live Earthquake Dashboard](ScreenShots/live_dashboard.png)

### 3. Grafana Pipeline Monitoring

Visualizes API request totals, requests per second and API target health.

![Grafana Dashboard](ScreenShots/grafana_dashboard.png)

### 4. Prometheus Target Health

Verifies that the QuakePulse API monitoring target is operational (UP).

![Prometheus Targets](ScreenShots/prometheus_targets.png)

### 5. Fault Tolerance — Dead Letter Queue

An invalid CSV batch containing a non-numeric magnitude is rejected and routed to the `quakes.dead` Dead Letter Queue.

![RabbitMQ Dead Letter Queue](ScreenShots/rabbitmq_dlq.png)

### 6. REST API Testing Using Postman

The `/quakes/recent` endpoint returns earthquake information in JSON format, including AI-related fields.

![Postman API Output](ScreenShots/postman_output.png)

### 7. Second USGS API — FDSN Query Endpoint

The ingestor retrieves earthquake data from two USGS endpoints:

- **API #1:** Rolling Summary Feed (`/summary/4.5_day.geojson`)
- **API #2:** FDSN Event Query API (`/fdsnws/event/1/query`)

Both responses are saved as raw GeoJSON files in `staging/raw/YYYY-MM-DD/` for replay and audit before their earthquake records are processed and stored idempotently in PostgreSQL.

![Postman Second API](ScreenShots/postman_second_api.png)

### 8. AI Anomaly Detection — Discord Alert

Isolation Forest identifies statistically unusual earthquake records and triggers Discord webhook notifications.

![Discord Anomaly Alert](ScreenShots/discord_alert.png)

### 9. Raw Data Staging

Raw USGS GeoJSON responses are stored in date-based staging directories for inspection, replay and audit.

![Staging Folder](ScreenShots/staging.png)

---

## 🧠 Key Engineering Decisions

### 1. Idempotent Database Operations

PostgreSQL uses:

```sql
INSERT ... ON CONFLICT (event_id) DO UPDATE
```

This prevents duplicate earthquake records when previously processed data is received again.

### 2. Manual RabbitMQ Acknowledgments

Workers acknowledge messages only after successful database processing.

If a worker crashes before acknowledging a message, RabbitMQ can redeliver it for processing.

### 3. Dead Letter Queue

Invalid messages are rejected using:

```python
basic_nack(requeue=False)
```

RabbitMQ routes these messages to the configured Dead Letter Queue for further inspection.

### 4. Unsupervised Machine Learning

QuakePulse uses the Isolation Forest algorithm from Scikit-learn.

The model identifies unusual observations based on patterns in available numerical features, such as earthquake magnitude and depth, without requiring labeled anomaly data.

### 5. Real-Time Communication

PostgreSQL NOTIFY/LISTEN and FastAPI WebSockets enable server-pushed dashboard updates instead of relying entirely on repeated browser requests.

### 6. Docker Containerization

Docker Compose provides a reproducible environment for the database, message broker, API, worker and monitoring services.

### 7. Persistent Monitoring

A Grafana Docker volume preserves dashboard data and configuration across container restarts.

### 8. Discord Alerting

Discord Webhooks provide a lightweight notification mechanism for communicating detected anomalies to operators.

### 9. Decoupling

The ingestor publishes messages to RabbitMQ without waiting for workers. If workers stop, messages accumulate in `quakes.raw` — proving stages are decoupled.

---

## ⚡ Scalability and Load Testing

QuakePulse includes a load-testing script designed to publish a burst of 1,000 messages to RabbitMQ.

### 1. Run the Load Test

```bash
python load_test.py
```

### 2. Scale the Worker Service

```bash
docker compose up -d --scale worker=4
```

Multiple workers can process messages concurrently, demonstrating horizontal scaling of the message-processing component.

The expected demonstration is that messages are processed in parallel and the queue eventually drains.

---

## 🎤 Viva / Demo Checklist

The following tests can be used to demonstrate the main features of QuakePulse.

| Test | Command / Action | Expected Result |
|---|---|---|
| **One-command startup** | `docker compose up -d --build` | Six containers running |
| **Live dashboard** | Open `http://localhost:8000/` | Live dashboard with automatic updates |
| **Grafana** | Open `http://localhost:3000` | Pipeline monitoring panels |
| **Prometheus** | Open `http://localhost:9090/targets` | `quakepulse-api` target UP |
| **Fault tolerance (DLQ)** | `python queue_producer.py` | Invalid messages routed to `quakes.dead` |
| **Idempotency** | Process the same batch twice | No duplicate database records |
| **Scaling** | Run `python load_test.py` and scale workers | Parallel message processing |
| **Decoupling** | Stop worker, publish messages, then restart worker | Messages accumulate and are processed after restart |
| **Two USGS APIs** | Check Postman API responses and staging folder | Both API responses available |
| **Raw data staging** | Inspect `staging/raw/` | Date-based GeoJSON files |

---

**Project:** QuakePulse — Real-Time Earthquake Alert & Anomaly Pipeline

**Project Status:** Complete — Final Submission
