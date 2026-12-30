# WattWise — AI-Powered Energy Consumption Intelligence

WattWise is a full-stack smart energy management platform that combines household electricity analytics, Machine Learning forecasting, and hallucination-free Generative AI (Google Gemini) into a live cloud application.

## Live Demo

- **Frontend (Vercel):** https://wattwise-ai-phi.vercel.app
- **Backend API & Swagger Docs (Render):** https://wattwise-zsdf.onrender.com/docs
- **Database:** MongoDB Atlas (`Cluster0`)

> *Note: The Render backend uses a free-tier instance and may take ~30–50 seconds to wake up on the first request.*

---

## Key Features

- **Authentication & Household Isolation:** Secure registration and login using Argon2 password hashing (`pwdlib`) and JWT Bearer tokens (`PyJWT`), with strict `household_id` data isolation.
- **CSV Ingestion & Live Dashboard:** Upload electricity meter CSVs (`timestamp, consumption_kwh, appliance`) with Pandas validation, Data Quality scoring, MongoDB Atlas persistence, and interactive Recharts visualizations.
- **Machine Learning Predictions:**
  - **Consumption Forecasting** (RandomForest Regressor)
  - **Anomaly Detection** (Classification with probability score)
  - **Household Clustering** (K-Means usage profiling)
- **Grounded Generative AI Assistant (Google Gemini):**
  - **AI Energy Chat (`/api/ai/chat`):** Natural-language Q&A backed by deterministic Python/Pandas consumption metrics (`data_summary.py`) so the LLM never guesses numbers.
  - **Personalized Recommendations (`/api/ai/recommendations`):** Prioritized energy-saving tips with supporting consumption evidence.
  - **Monthly Energy Reports (`/api/ai/monthly-report`):** Structured JSON summaries with downloadable Markdown (`.md`) export.
  - **Safeguards (`validators.py`):** Prompt-injection detection, numerical claim verification, and deterministic fallback (`AI_MOCK_MODE`).

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 19, Vite, Axios, Recharts, Lucide React (Vercel) |
| **Backend** | Python, FastAPI, Uvicorn, Pydantic v2, PyJWT, Argon2 (Render) |
| **Database** | MongoDB Atlas (`PyMongo` Async) |
| **Machine Learning** | Scikit-Learn, Joblib, Pandas, NumPy |
| **Generative AI** | Google Gemini (`google-genai` SDK), Pytest (18/18 tests passing) |

---

## Local Setup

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

### 3. Run GenAI Tests
```powershell
python -m pytest genai/tests -v
```
