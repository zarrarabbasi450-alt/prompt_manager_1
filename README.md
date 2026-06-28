# Prompt Manager 1

Full-stack Prompt Manager System built for ATS Week 1.

## Folder Structure

- `frontend/` — React + Vite frontend
- `prompt-service/` — Backend for prompt service (FastAPI + PostgreSQL)
- `review-service/` — Backend for review service (FastAPI + JSON storage)
- `reviews/` — Review JSON storage for review-service
- `nginx.conf.example` — Nginx configuration example
- `seed_prompts.py` — Script to populate sample prompts

## Setup

1. Create PostgreSQL database:
```sql
CREATE DATABASE prompt_manager;