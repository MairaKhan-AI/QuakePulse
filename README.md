# 🌍 QuakePulse: Real-Time Earthquake Alert & Anomaly Pipeline

**Project Status:** Complete — Final Submission

QuakePulse is a fault-tolerant, real-time earthquake data pipeline that collects live earthquake information from the **USGS Earthquake Catalog**, processes data using parallel Docker workers and unsupervised machine learning, and stores validated records in PostgreSQL.

The system uses RabbitMQ for message queuing and Dead Letter Queue (DLQ) handling, Isolation Forest for anomaly detection, and FastAPI WebSockets for real-time earthquake updates. Prometheus and Grafana provide monitoring and pipeline observability, while Discord Webhooks deliver anomaly alerts.

---

## 📖 Problem Statement

Earthquake monitoring systems can experience several problems:

- **API failures and rate limits:** Dashboards may display outdated earthquake information.
- **Worker crashes:** Messages can be lost during processing.
- **Invalid data:** Corrupted records can interrupt the pipeline.
- **Limited monitoring:** Operators may not immediately know when unusual events occur.

QuakePulse addresses these challenges through a system designed around three important principles:

1. **Fault tolerance:** Failed messages are handled using RabbitMQ acknowledgments and a Dead Letter Queue.
2. **Idempotency:** Duplicate earthquake records are prevented using PostgreSQL upserts.
3. **Observability:** Prometheus and Grafana monitor pipeline health and API performance.

In addition to collecting earthquake information, QuakePulse uses machine learning to identify statistically unusual seismic events and generate alerts.

---

## 🏗️ System Architecture

The following diagram illustrates the complete data flow:

```text
                USGS EARTHQUAKE API
                  (GeoJSON Feed)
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
                  CSV INBOX / BATCHES
                         |
                         v
                     RABBITMQ
                    (quakes.raw)
                         |
             +-----------+-----------+
             |                       |
             v                       v
         WORKER                 DEAD LETTER
       (worker.py)              QUEUE (DLQ)
             |
             v
       DATA VALIDATION
             |
             v
         POSTGRESQL
       (quake_events)
             |
     +-------+----------+----------------+
     |                  |                |
     v                  v                v
  AI MODEL          FASTAPI          PROMETHEUS
  IsolationForest   main.py          Metrics
     |                  |                |
     v                  v                v
 Anomaly Score      WebSocket        GRAFANA
     |                  |
     v                  v
 DISCORD ALERT      LIVE DASHBOARD
```

### Data Processing Workflow

1. The ingestor retrieves earthquake information from the USGS API.
2. APScheduler automatically triggers data collection every five minutes.
3. Earthquake records are prepared as CSV batches.
4. RabbitMQ receives and distributes messages through the `quakes.raw` queue.
5. Docker workers validate and process incoming records.
6. Invalid messages are rejected and routed to the Dead Letter Queue.
7. Valid records are stored in PostgreSQL using idempotent database operations.
8. Isolation Forest calculates anomaly scores and identifies unusual events.
9. Discord Webhooks send alerts when anomalies are detected.
10. FastAPI broadcasts database updates to connected WebSocket clients.
11. Prometheus collects application metrics, which are displayed in Grafana.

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
│   ├── docker_compose_ps.png
│   ├── live_dashboard.png
│   ├── grafana_dashboard.png
│   ├── prometheus_targets.png
│   ├── rabbitmq_dlq.png
│   ├── postman_output.png
│   └── discord_alert.png
│
├── csv_inbox/
│   ├── good_quakes.csv
│   └── bad_quakes.csv
│
├── compose.yaml
├── init.sql
├── prometheus.yml
│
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
| `ingestor.py` | Retrieves earthquake data from USGS |
| `setup_db.py` | Creates initial database tables |
| `update_db.py` | Updates database schema for AI fields |
| `ai_model.py` | Performs Isolation Forest anomaly detection |
| `main.py` | Runs FastAPI, REST endpoints and WebSocket server |
| `worker.py` | Consumes, validates and processes RabbitMQ messages |
| `queue_producer.py` | Publishes CSV batches to RabbitMQ |
| `load_test.py` | Tests message processing under a 1,000-message burst |
| `discord_alert.py` | Sends anomaly notifications through Discord |
| `csv_inbox/` | Contains sample valid and invalid CSV batches |
| `ScreenShots/` | Contains project verification screenshots |

---

## 🚀 How to Run the Project

### Prerequisites

Make sure the following software is installed:

- Python 3.9 or later
- Docker Desktop
- Git (optional, for repository management)

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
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

**Note:** The credentials shown above are the project's stated local development defaults. Actual values depend on the configuration in `compose.yaml`.

---

## 🧪 Verification & Proof of Concept

The following screenshots demonstrate the main functionality of QuakePulse.

### 1. Docker Compose — Service Startup

All six Docker services start through a single Docker Compose command.

![Docker Compose Services](ScreenShots/docker_compose_ps.png)

### 2. Live WebSocket Earthquake Dashboard

The dashboard displays earthquake records and maintains a live WebSocket connection.

New database updates are pushed automatically through PostgreSQL `NOTIFY` / `LISTEN` and FastAPI WebSockets, without manually refreshing the browser.

![Live Earthquake Dashboard](ScreenShots/live_dashboard.png)

### 3. Grafana Pipeline Monitoring

Grafana visualizes application metrics collected through Prometheus, including:

- Total API requests
- API requests per second
- API target health

![Grafana Dashboard](ScreenShots/grafana_dashboard.png)

### 4. Prometheus Target Health

The Prometheus Targets page verifies that the QuakePulse API monitoring target is operational.

Expected target status: **UP**

![Prometheus Targets](ScreenShots/prometheus_targets.png)

### 5. Fault Tolerance — Dead Letter Queue

An invalid CSV batch containing a non-numeric magnitude is rejected during worker validation.

RabbitMQ routes the rejected message to the `quakes.dead` Dead Letter Queue instead of allowing the invalid record to interrupt normal processing.

![RabbitMQ Dead Letter Queue](ScreenShots/rabbitmq_dlq.png)

### 6. REST API Testing Using Postman

The `/quakes/recent` endpoint returns earthquake information in JSON format.

The response includes fields such as:

- `event_id`
- `magnitude`
- `location`
- `depth`
- `anomaly_score`
- `is_anomaly`

![Postman API Output](ScreenShots/postman_output.png)

### 7. AI Anomaly Detection — Discord Alert

The Isolation Forest model identifies statistically unusual earthquake records and triggers Discord webhook notifications.

![Discord Anomaly Alert](ScreenShots/discord_alert.png)

---

## 🧠 Key Engineering Decisions

The following decisions demonstrate the main technical concepts implemented in QuakePulse.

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

Since labeled earthquake anomaly data is not required, the model identifies unusual observations based on patterns in the available numerical features, such as earthquake magnitude and depth.

### 5. Real-Time Communication

PostgreSQL `NOTIFY` / `LISTEN` and FastAPI WebSockets enable server-pushed dashboard updates.

This avoids relying entirely on repeated browser requests to check for new earthquake records.

### 6. Docker Containerization

Docker Compose provides a reproducible environment for the database, message broker, API, worker and monitoring services.

### 7. Persistent Monitoring

A Grafana Docker volume preserves dashboard data and configuration across container restarts.

### 8. Discord Alerting

Discord Webhooks provide a lightweight notification mechanism for communicating detected anomalies to operators.

---

## ⚡ Scalability and Load Testing

QuakePulse includes a load-testing script designed to publish a burst of 1,000 messages to RabbitMQ.

Run:

```bash
python load_test.py
```

To scale the worker service:

```bash
docker compose up -d --scale worker=4
```

Multiple worker instances can process messages concurrently, demonstrating horizontal scaling of the message-processing component.

The expected demonstration is that messages are processed in parallel and the queue eventually drains.

---

## 🗺️ Future Improvements

The following features can further improve QuakePulse:

- [ ] Move hardcoded credentials into environment variables using `.env` and Docker secrets.
- [ ] Add Pushgateway metrics for short-lived ingestion processes.
- [ ] Integrate a Leaflet.js map to visualize earthquake epicenters.
- [ ] Perform advanced load testing using k6.
- [ ] Develop an exploratory data analysis notebook to investigate USGS earthquake distributions.
- [ ] Improve anomaly detection using additional seismic features and historical data.

---

## 🔒 Security Considerations

The current implementation uses inline Docker credentials for local proof-of-concept purposes.

For production deployment, credentials and sensitive configuration values should be externalized using environment variables, `.env` files excluded from version control, or Docker secrets.

The current system is intended as an educational and technical demonstration rather than a production-grade earthquake early-warning service.

---

## 🎯 Project Objectives Achieved

QuakePulse demonstrates the integration of several important software engineering and data engineering concepts:

- Real-time API data ingestion
- Automated ETL processing
- Message-driven architecture
- Parallel worker processing
- Data validation and fault tolerance
- Idempotent database storage
- Unsupervised machine learning
- Real-time WebSocket communication
- Application monitoring and visualization
- Automated anomaly notifications
- Docker-based service orchestration

**QuakePulse brings together data engineering, machine learning, distributed processing and real-time monitoring in one integrated earthquake analytics pipeline.**

---

**Project:** QuakePulse — Real-Time Earthquake Alert & Anomaly Pipeline  
**Status:** Complete — Final Submission