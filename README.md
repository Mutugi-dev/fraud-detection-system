# 🛡️ Real-Time Fraud Detection System

An enterprise-grade, event-driven microservices architecture for detecting credit card fraud in real-time.

## 🏗️ Architecture
This system processes high-velocity transaction streams using a decoupled producer-consumer pattern:
1.  **Ingestion:** Python Producer generates synthetic transaction data (using Faker).
2.  **Queuing:** RabbitMQ buffers events to handle traffic spikes.
3.  **Detection:** A Scikit-Learn Isolation Forest model (ML) combined with Rule-Based Logic analyzes transactions.
4.  **Storage:** PostgreSQL stores flagged anomalies.
5.  **Visualization:** A Real-Time Streamlit Dashboard monitors the system health.

## 🛠️ Tech Stack
* **Language:** Python 3.10+
* **Message Broker:** RabbitMQ
* **Database:** PostgreSQL
* **ML Engine:** Scikit-Learn (Isolation Forest)
* **Frontend:** Streamlit & Altair

## 🚀 How to Run Locally

### 1. Prerequisites
Ensure you have **RabbitMQ** and **PostgreSQL** installed and running.
* RabbitMQ Dashboard: `http://localhost:15672`
* Postgres Connection: `localhost:5432`

### 2. Install Dependencies
```bash
pip install -r requirements.txt