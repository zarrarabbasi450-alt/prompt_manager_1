# app/db/deps.py

from app.db.database import connect

def get_db():
    db = connect()
    try:
        yield db
    finally:
        db.close()
