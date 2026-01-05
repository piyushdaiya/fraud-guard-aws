# Real-Time Fraud Detection & Drift Monitoring System

## 1. Executive Summary
This project demonstrates a production-grade Solution Architecture for detecting financial fraud in real-time (<200ms). It addresses the dual challenges of **Latency** (using Redis/Stream Processing) and **Model Decay** (using Asynchronous Drift Detection).

## 2. Architecture Overview
The system follows a microservices pattern orchestrated via Docker (Local POC) or AWS (Production).

* **Ingestion:** Simulates high-throughput card swipes (Kinesis/Redis List).
* **Feature Engineering:** Stateful stream processing to calculate "Velocity" and "Volume" (Flink/Python).
* **Inference:** XGBoost model serving with sub-millisecond feature retrieval.
* **Observability:** Decoupled Data Drift detection using the Kolmogorov-Smirnov test.

## 3. How to Run (Local POC)

### Prerequisites
* Docker & Docker Compose installed.

### Steps
1.  **Train the Model (One-time setup):**
    ```bash
    # Uses the docker container to run the training script and save the .pkl file
    docker-compose run --rm inference-engine python src/model/train.py
    ```

2.  **Start the Architecture:**
    ```bash
    docker-compose up --build
    ```

3.  **Observe the Logs:**
    * **Traffic-Gen:** Generating transactions.
    * **Processor:** Aggregating data in Redis.
    * **Inference:** Blocking/Allowing transactions.
    * **Monitor:** Periodically printing "🟢 SYSTEM HEALTHY" or "🔴 DRIFT DETECTED".

## 4. Architectural Highlight: Performance Isolation
A critical design decision in this project is **Performance Isolation**. 

The **Drift Monitor** (`src/monitoring`) runs as an independent service separate from the **Inference Engine** (`src/model`).
* **Why?** Statistical tests (KS-Test) are CPU intensive. Running them inside the transaction loop would spike latency.
* **Solution:** We use an asynchronous logging pattern (Shared Volume/S3). The inference engine logs events without blocking, and the monitor consumes them at its own pace.