# 🌌 FlowForge: Enterprise-Grade Distributed Data Synthesis Engine

[![Airflow](https://img.shields.io/badge/Orchestration-Apache%20Airflow%202.x-017CEE?logo=apache-airflow&logoColor=white)](https://airflow.apache.org/)
[![PostgreSQL](https://img.shields.io/badge/Storage-PostgreSQL-336791?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Redis](https://img.shields.io/badge/State-Redis%20Caching-DC382D?logo=redis&logoColor=white)](https://redis.io/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Prometheus](https://img.shields.io/badge/Monitoring-Prometheus-E6522C?logo=prometheus&logoColor=white)](https://prometheus.io/)

**FlowForge** is a high-performance, fault-tolerant data orchestration engine designed to transform chaotic, multi-source web data into structured, actionable intelligence. It leverages a modern distributed architecture to handle large-scale data ingestion, enrichment, and resolution with surgical precision.

---

## 🏗️ System Architecture

The engine operates on a strictly decoupled, 4-stage pipelining architecture orchestrated by **Apache Airflow**. Each stage is idempotent, self-healing, and state-tracked via **Redis checkpoints**.

```mermaid
graph TD
    subgraph Ingestion_Layer
        A[External Web Sources] -->|Scraping| B[Proxy-Rotated Scraper]
        B --> C[(Raw Records)]
    end

    subgraph Synthesis_Layer
        C --> D[Normalization Engine]
        D --> E[Sentiment & Quality Scorer]
        E --> F[(Enriched Records)]
    end

    subgraph Spatial_Intelligence
        F --> G[Deterministic Geocoder]
        G --> H[(Geolocated Records)]
    end

    subgraph Resolution_Layer
        H --> I[MD5 Canonical Hash Resolution]
        I --> J[(Final Canonical Records)]
    end

    subgraph Operational_Control
        K[Redis State Store] -.-> B
        K -.-> D
        K -.-> G
        K -.-> I
        L[Airflow Scheduler] --> B
        L --> D
        L --> G
        L --> I
    end
```

---

## 🛠️ Technological Nerve Center

### 1. Resilient Ingestion Fabric
The ingestion layer features a multi-threaded scraping engine with:
- **Proxy Rotation:** Bypasses rate-limiting via dynamic request routing.
- **Pagination Depth Control:** Configurable recursion limits to prevent runaway tasks.
- **Redis Checkpointing:** Persists scraping progress to allow resume-from-failure without data duplication.

### 2. Semantic Synthesis & Scoring
Beyond raw storage, FlowForge computes complex metadata:
- **Sentiment Analysis:** Tokenized word-density scoring to quantify textual polarity.
- **Quality Metrics:** Heuristic-based scoring using token diversity and length ratios to filter noise from high-value content.

### 3. Identity Resolution (Deduplication)
The system employs an MD5-based fingerprinting algorithm to identify near-duplicate records across disparate sources, collapsing them into a single **Canonical Record** while maintaining a full lineage of raw source IDs.

### 4. Operational Telemetry
Full-stack observability is baked into the core:
- **Prometheus & Grafana:** Real-time dashboards tracking record throughput, error rates, and database latencies.
- **FastAPI Metrics API:** Low-latency endpoints for health checks and pipeline summary statistics.

---

## 🌍 Real-World Implementation Scenarios

| Use Case | Execution Logic |
| :--- | :--- |
| **Market Intelligence** | Aggregating competitor pricing and public sentiment from hundreds of retail portals simultaneously. |
| **Media Monitoring** | Real-time tracking of global news trends and content quality filtering for news aggregators. |
| **Lead Generation** | Cleaning and de-duplicating cross-platform contact data to ensure CRM integrity. |
| **Scientific Research** | Harvesting peer-reviewed abstracts and computing relevance scores based on keyword density. |

---

## 🚀 The Future: Roadmap to Autonomous ETL

FlowForge is evolving towards a zero-human-intervention model:

- [ ] **AI-Driven Deduping:** Replacing MD5 hashing with **Vector Embeddings (FAISS)** to detect semantic duplicates (paraphrases).
- [ ] **Streaming Ingestion:** Moving from batch-based Airflow DAGs to real-time processing via **Kafka/RabbitMQ**.
- [ ] **LLM Enrichment:** Integrating OpenAI/Anthropic APIs for automated summarization and entity extraction.
- [ ] **Auto-Scaling Workers:** Kubernetes-native scaling based on Redis queue depth.

---

## ⚙️ Deployment & Orchestration

### Prerequisites
- Docker & Docker Compose
- Python 3.10+

### Launch Sequence
1. **Initialize Environment:**
   ```bash
   cp .env.example .env
   ```
2. **Ignite the Cluster:**
   ```bash
   docker compose up --build -d
   ```
3. **Start the Frontend Dashboard:**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
4. **Access Control Panels:**
   - **Frontend Dashboard:** [http://localhost:3000](http://localhost:3000)
   - **Airflow Orchestrator:** [http://localhost:8080](http://localhost:8080) (Admin/Admin)
   - **Monitoring Dashboard:** [http://localhost:3020](http://localhost:3020)
   - **Metrics API:** [http://localhost:8000/docs](http://localhost:8000/docs)

### Diagnostic Commands
```bash
# Verify Pipeline State via Redis
docker compose exec redis redis-cli HGETALL etl:checkpoint:ingestion

# Performance Benchmarking
docker compose run --rm airflow-webserver pytest tests/
```

---

## 📝 Project Details

- **Author**: Shruti Mistry ([@shrutimistry964](https://github.com/shrutimistry964))
- **Repository**: [github.com/shrutimistry964/FlowForge](https://github.com/shrutimistry964/FlowForge)

---

> **FlowForge** — *Turning the world's unstructured noise into the data of tomorrow.*
