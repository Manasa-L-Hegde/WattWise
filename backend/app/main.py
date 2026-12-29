from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.database import connect_db, close_db
from app.routes import auth, users, records, data, ml, ai, reports

@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    yield
    await close_db()

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="WattWise – AI-Powered Energy Consumption Intelligence API",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for router in (auth.router, users.router, records.router, data.router,
               ml.router, ai.router, reports.router):
    app.include_router(router, prefix="/api")

@app.get("/", tags=["System"])
async def root():
    return {"application": "WattWise", "message": "Backend is running"}

@app.get("/health", tags=["System"])
async def health():
    return {"status": "healthy"}
