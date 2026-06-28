from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import prompts
from app.db.database import Base, engine

# Create DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Prompt Service")

# CORS for frontend dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

# Include routers
app.include_router(prompts.router, prefix="/api")