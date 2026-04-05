# 🚀 OpsNerve

**Level 5 Autonomous Site Reliability Engineering (SRE) Agent**

[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/release/python-3120/)
[![Docker](https://img.shields.io/badge/container-native-emerald.svg)](https://www.docker.com/)
[![Gemini 2.5 Flash](https://img.shields.io/badge/AI-Gemini_2.5_Flash-orange.svg)](https://deepmind.google/technologies/gemini/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

OpsNerve is an experimental, AI-driven SRE tool designed to autonomously diagnose and remediate server outages in real-time. By combining multimodal vision models with Retrieval-Augmented Generation (RAG), OpsNerve "sees" telemetry graphs, "reads" raw crash logs, matches the failure to internal company runbooks, and proposes actionable execution plans to human operators.

---

## 📑 Table of Contents
- [Core Features](#-core-features)
- [System Architecture](#-system-architecture)
- [Prerequisites](#-prerequisites)
- [Quickstart Guide](#-quickstart-guide)
- [Project Structure](#-project-structure)
- [Tech Stack](#-tech-stack)
- [Future Roadmap](#-future-roadmap)

---

## ✨ Core Features

* 👁️ **Multimodal Telemetry Ingestion:** Processes both raw text logs (e.g., Kubernetes pod crashes) and visual metric graphs (e.g., memory spike charts) simultaneously.
* 📚 **Vectorized Runbooks (RAG):** Uses `gemini-embedding-001` to instantly search and retrieve the most relevant mitigation strategies from a company's internal vector database based on the AI's diagnosis.
* 💻 **Agentic Terminal UI:** A blazing-fast, beautiful command-line interface built with `Rich`, featuring markdown rendering, loading states, and human-in-the-loop execution controls.
* 🐳 **Container-Native Brain:** The FastAPI backend is fully containerized for daemonless deployment via Podman or Docker, ensuring absolute consistency across environments.

---

## 🧠 System Architecture

```mermaid
graph TD;
    A[Monitoring Alert e.g. Grafana] -->|Webhook payload: Logs + Base64 Graph| B(OpsNerve FastAPI Backend);
    B --> C{Multimodal Diagnosis};
    C -->|Gemini 2.5 Flash| D[Root Cause Analysis];
    D --> E[Vector Embeddings];
    E -->|Cosine Similarity| F[(Runbook Vector DB)];
    F --> G[Agentic Execution Plan];
    G --> H[Human-in-the-Loop CLI];
    H -->|Approve/Deny| I[Kubernetes/Infrastructure Patch];
    ⚙️ Prerequisites
Before you begin, ensure you have met the following requirements:

Docker or Podman installed on your system.

Python 3.12+ installed locally (for the CLI).

A Google Gemini API Key (Get one from Google AI Studio).

🚀 Quickstart Guide
1. Clone & Configure
Clone the repository and set up your environment variables:

Bash

git clone [https://github.com/yourusername/opsnerve.git](https://github.com/yourusername/opsnerve.git)
cd opsnerve

# Create your environment file
echo 'GEMINI_API_KEY="your_actual_api_key_here"' > .env
2. Boot the AI Brain (Backend)
Launch the containerized backend natively. This exposes the FastAPI reasoning engine on port 8000.

Bash

# Using Docker
docker compose up --build -d

# Or using Podman (Linux Native)
podman compose up --build -d
(Check health status at http://localhost:8000/docs)

3. Launch the Hacker CLI
In a separate terminal, initialize your Python environment and start the agentic interface:

Bash

python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Run the autonomous agent
python cli.py
📂 Project Structure
Plaintext

opsnerve/
│
├── main.py               # The FastAPI Brain (RAG & Multimodal logic)
├── cli.py                # The interactive 'Rich' terminal UI
├── requirements.txt      # Python dependencies
├── Dockerfile            # Container build instructions (Python 3.12 slim + libgl1)
├── docker-compose.yml    # Container orchestration
├── .env.example          # Example environment variables
└── README.md             # Project documentation
🛠️ Tech Stack
Backend Framework: FastAPI, Uvicorn, Pydantic

AI & Machine Learning: Google GenAI SDK (gemini-2.5-flash, gemini-embedding-001), NumPy

Image Processing: Pillow, Matplotlib

Terminal Interface: Rich

Infrastructure: Docker / Podman

🔮 Future Roadmap
[ ] Live Kubernetes Integration: Replace simulated telemetry with real-time kube-state-metrics polling.

[ ] Slack/Teams Bot: Move the Human-in-the-Loop approval step to an enterprise chat interface (e.g., Slackbot).

[ ] Automated Rollbacks: If the AI's execution plan degrades cluster health further, automatically trigger an undo deployment.

Disclaimer: This is an experimental agentic system. Always test infrastructure automation tools in a staging sandbox before granting them production cluster access.
