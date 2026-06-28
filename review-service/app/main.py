from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import reviews

app = FastAPI(title="Review Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(reviews.router, prefix="/api")