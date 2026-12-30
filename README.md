# ⚡ WattWise — AI-Powered Energy Consumption Intelligence

![React](https://img.shields.io/badge/Frontend-React%2019%20%2B%20Vite-61DAFB?style=flat-square&logo=react&logoColor=black)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![MongoDB](https://img.shields.io/badge/Database-MongoDB%20Atlas-47A248?style=flat-square&logo=mongodb&logoColor=white)
![Gemini](https://img.shields.io/badge/GenAI-Google%20Gemini-4285F4?style=flat-square&logo=google&logoColor=white)
![Scikit-Learn](https://img.shields.io/badge/ML-Scikit--Learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)

**WattWise** is a full-stack smart energy management platform that transforms raw household electricity meter readings into interactive visual analytics, Machine Learning forecasts, and hallucination-free Generative AI insights.

---

## 🌐 Live Deployment

| Service | Platform | Link |
| :--- | :--- | :--- |
| **Frontend Web App** | Vercel | https://wattwise-ai-phi.vercel.app |
| **Backend API & Swagger Docs** | Render | https://wattwise-zsdf.onrender.com/docs |
| **Cloud Database** | MongoDB Atlas | `Cluster0` (`wattwise` database) |

> *Note: The Render backend runs on a free-tier instance and may take ~30–50 seconds to wake up on the initial request.*

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    U["User Browser (React + Vite on Vercel)"] -->|Axios + JWT Bearer| B["FastAPI Backend (Render)"]
    B -->|PyMongo Async| D[("MongoDB Atlas\nusers / households / records")]
    B -->|Forecast / Anomaly / Cluster| M["Scikit-Learn ML Engine\n(ml/prediction_service.py)"]
    B -->|Grounded Metrics + Prompt| G["GenAI Module (Member 3)\ndata_summary.py → Gemini → validators.py"]
```

---

## ✨ Key Features

- **Secure Authentication & Household Isolation:** Argon2 password hashing (`pwdlib`), stateless JWT Bearer authentication (`PyJWT`), and strict `household_id` scoping across all queries.
- **CSV Ingestion & Live Analytics:** Upload meter CSVs (`timestamp, consumption_kwh, appliance`) with Pandas validation, Data Quality scoring, MongoDB Atlas persistence, and interactive Recharts visualizations.
- **Machine Learning Predictions (`/api/ml/predict`):**
  - **Forecasting:** RandomForest Regressor predicting consumption from temporal & lag features.
  - **Anomaly Detection:** Classifier flagging abnormal usage spikes with probability scores.
  - **Household Clustering:** K-Means segmentation into usage profiles.
- **Hallucination-Free Generative AI (`/api/ai/*`):**
  - **Deterministic Grounding (`data_summary.py`):** Computes exact kWh, peak hours, weekday/weekend splits, month-over-month deltas, and INR cost estimates in Python/Pandas before calling Gemini.
  - **AI Energy Chat (`/api/ai/chat`):** Conversational Q&A with bounded history and verified KPI cards.
  - **Personalized Recommendations (`/api/ai/recommendations`):** Prioritized tips backed by explicit consumption evidence.
  - **Monthly Energy Reports (`/api/ai/monthly-report`):** Structured JSON reports with downloadable Markdown (`.md`) export.
  - **Safety Guardrails (`validators.py`):** Blocks prompt-injection attempts and validates unit-bearing numerical claims (`kWh`, `%`, `INR`) with automatic deterministic fallback.

---

## 📡 Core API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/auth/register` | Register a new user and household |
| `POST` | `/api/auth/login` | Authenticate and obtain JWT access token |
| `POST` | `/api/data/upload` | Validate CSV readings and store in MongoDB Atlas |
| `GET` | `/api/reports/summary` | Retrieve total and average kWh for the household |
| `GET` | `/api/reports/daily` | Retrieve daily aggregated consumption series |
| `POST` | `/api/ml/predict` | Run `forecast`, `anomaly_detection`, or `clustering` |
| `POST` | `/api/ai/chat` | Ask the grounded Gemini Energy Assistant |
| `POST` | `/api/ai/recommendations` | Generate evidence-backed energy-saving tips |
| `POST` | `/api/ai/monthly-report` | Generate monthly summary + Markdown export |

---

## 🛠️ Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 19, Vite, Axios, Recharts, Lucide React |
| **Backend** | Python, FastAPI, Uvicorn, Pydantic v2, PyJWT, Argon2 |
| **Database** | MongoDB Atlas (`PyMongo` Async) |
| **Machine Learning** | Scikit-Learn, Joblib, Pandas, NumPy |
| **Generative AI** | Google Gemini (`google-genai` SDK), Pytest (**18/18 tests passing**) |

---

## 🚀 Local Setup

### 1. Frontend
```powershell
npm install
# Create root .env with: VITE_API_BASE_URL=http://127.0.0.1:8000/api
npm run dev -- --port 5173
```

### 2. Backend (with ML & GenAI)
```powershell
pip install -r backend/requirements.txt -r genai/requirements.txt -r ml/requirements.txt
# Configure backend/.env from backend/.env.example (MONGODB_URI, JWT_SECRET_KEY, GEMINI_API_KEY)
cd backend
python -m uvicorn app.main:app --reload --port 8000
```

### 3. Run GenAI Automated Tests
```powershell
python -m pytest genai/tests -v
```
