# WattWise Backend

FastAPI backend starter aligned to the WattWise project synopsis and the existing
React/Vite frontend. Python 3.11 is recommended.

## Folder structure
- `app/main.py`: FastAPI application and router registration
- `app/core`: environment settings and password/JWT security
- `app/routes`: auth, users, CRUD records, CSV upload, ML, GenAI and reports
- `app/schemas`: request validation
- `app/services`: module-to-module HTTP gateway
- `app/database.py`: MongoDB Atlas connection

## Run on Windows (PowerShell)
Run these commands from the repository root:

```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `backend/.env`. Add the MongoDB Atlas connection string and replace the JWT
secret with a long random value. Never commit `.env` or share its credentials.

Start the backend:
```powershell
python -m uvicorn app.main:app --reload --port 8000
```

Open http://127.0.0.1:8000/docs

## Test the API
1. POST `/api/auth/register` with name, email, password and household_name.
2. Copy `access_token` from the response.
3. Click Authorize in Swagger and paste the token.
4. Try GET `/api/users/me`.
5. Create a manual reading using POST `/api/records`.
6. Upload a CSV using POST `/api/data/upload`.
7. View GET `/api/reports/summary` and `/api/reports/daily`.

CSV format:
```csv
timestamp,consumption_kwh,appliance
2026-12-01T00:00:00,0.18,whole_house
2026-12-01T01:00:00,0.15,whole_house
```
The starter CSV route performs basic Pandas validation and saves records. It does
not yet call the team's complete PySpark/ETL pipeline; connect that implementation
once its Python function or HTTP API contract is confirmed.

## Team module integration
The backend exposes integration routes:
- Member 3 GenAI: `/api/ai/chat` and `/api/ai/recommendations`
- Member 4 ML: `/api/ml/predict` (send task `forecast`, `anomaly_detection`, or `clustering`)
- Member 5 ETL: `/api/data/upload` currently provides basic Pandas validation; wire in the
  full ETL implementation after confirming its function name, parameters and output.
Set `GENAI_SERVICE_URL` and `ML_SERVICE_URL` in `.env` to the base URLs of those
services. The forwarded paths and JSON payloads must be agreed with the respective
module owners before integration. The routes return HTTP 503 while not configured.

## Frontend connection
The uploaded frontend already has Axios installed. Add a frontend `.env` file:
`VITE_API_BASE_URL=http://127.0.0.1:8000/api`
Create an Axios instance using `import.meta.env.VITE_API_BASE_URL`.
For local development the frontend runs on Vite's configured port (normally 5173).

## Running on each team member's computer
Every member clones/pulls the same repository and creates their own:
- `backend/.venv` (Python packages)
- `backend/.env` (private local settings)

Never push `.venv` or `.env`. To use one shared MongoDB Atlas database, the project
owner must create database users and allow their network access. Do not expose the
database publicly with unrestricted network access.

## Security and project notes
- Public registration always creates a `household_user`; it cannot self-assign admin.
  Provision administrator accounts through a trusted, separate process.
- Passwords are hashed with Argon2; protected routes require JWT bearer tokens.
- Household-scoped record queries prevent one household from reading another's records.
- This is an integration starter, not a production security audit. Add tests, rate limiting,
  password reset/email verification, audit logs, pagination and stricter operational controls
  before public deployment.
- AWS S3, CloudWatch, Docker and Nginx deployment are separate deployment tasks.
