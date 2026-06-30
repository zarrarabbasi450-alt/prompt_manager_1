import asyncio
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID, uuid4

import httpx
from dotenv import load_dotenv

from app.models.review_model import Review
from app.schemas.review_schema import ReviewCreate

load_dotenv()

REPO_ROOT = Path(__file__).resolve().parents[3]
REVIEWS_DIR = Path(os.getenv("REVIEWS_DIR", REPO_ROOT / "reviews")).resolve()
PROMPT_SERVICE_URL = os.getenv(
    "PROMPT_SERVICE_URL", "http://127.0.0.1:8000"
).rstrip("/")
TIMEOUT = httpx.Timeout(connect=3.0, read=30.0, write=10.0, pool=5.0)

REVIEWS_DIR.mkdir(parents=True, exist_ok=True)


class ReviewServiceError(Exception):
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail


def _serialize_review(review: Review) -> dict:
    payload = review.model_dump()
    payload["reviewed_at"] = review.reviewed_at.isoformat()
    return payload


async def _fetch_target(
    client: httpx.AsyncClient, target_type: str, target_id: str
) -> dict:
    path = (
        f"/api/prompts/{target_id}"
        if target_type == "prompt"
        else f"/api/chats/{target_id}"
    )
    try:
        response = await client.get(f"{PROMPT_SERVICE_URL}{path}")
        response.raise_for_status()
        return response.json()
    except httpx.ReadTimeout as exc:
        raise ReviewServiceError(504, "Prompt service timed out") from exc
    except httpx.ConnectError as exc:
        raise ReviewServiceError(503, "Prompt service is unreachable") from exc
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 404:
            raise ReviewServiceError(404, f"{target_type.title()} not found") from exc
        raise ReviewServiceError(
            502, f"Prompt service returned {exc.response.status_code}"
        ) from exc
    except (httpx.RequestError, ValueError) as exc:
        raise ReviewServiceError(503, "Prompt service request failed") from exc


def _write_review(payload: dict) -> None:
    path = REVIEWS_DIR / f"{payload['id']}.json"
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)


async def create_review(review_data: ReviewCreate, client: httpx.AsyncClient):
    target_id = (
        review_data.prompt_id
        if review_data.target_type == "prompt"
        else review_data.chat_id
    )
    target = await _fetch_target(client, review_data.target_type, target_id)
    snapshot = (
        target["content"]
        if review_data.target_type == "prompt"
        else json.dumps(target, ensure_ascii=False, indent=2)
    )
    review = Review(
        id=str(uuid4()),
        target_type=review_data.target_type,
        prompt_id=review_data.prompt_id,
        chat_id=review_data.chat_id,
        snapshot=snapshot,
        reviewer_name=review_data.reviewer_name,
        score=review_data.score,
        feedback=review_data.feedback,
        reviewed_at=datetime.now(timezone.utc),
    )
    payload = _serialize_review(review)
    await asyncio.to_thread(_write_review, payload)
    return payload


def _read_reviews(prompt_id: str | None = None, chat_id: str | None = None):
    results = []
    for path in REVIEWS_DIR.glob("*.json"):
        try:
            with path.open("r", encoding="utf-8") as handle:
                review = json.load(handle)
        except (json.JSONDecodeError, OSError):
            continue
        if prompt_id and str(review.get("prompt_id")) != str(prompt_id):
            continue
        if chat_id and str(review.get("chat_id")) != str(chat_id):
            continue
        results.append(review)
    return sorted(results, key=lambda item: item.get("reviewed_at", ""), reverse=True)


async def get_reviews(prompt_id: str | None = None, chat_id: str | None = None):
    return await asyncio.to_thread(_read_reviews, prompt_id, chat_id)


def _read_review(review_id: str):
    path = REVIEWS_DIR / f"{review_id}.json"
    if not path.exists():
        return None
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


async def get_review_by_id(review_id: UUID):
    return await asyncio.to_thread(_read_review, str(review_id))


def _delete_review(review_id: str) -> bool:
    path = REVIEWS_DIR / f"{review_id}.json"
    if not path.is_file():
        return False
    path.unlink()
    return True


async def delete_review(review_id: UUID) -> bool:
    return await asyncio.to_thread(_delete_review, str(review_id))


async def get_chat_summary(chat_id: str):
    reviews = await get_reviews(chat_id=chat_id)
    if not reviews:
        return {"chat_id": chat_id, "average_score": None, "feedback": []}
    average = sum(review["score"] for review in reviews) / len(reviews)
    feedback = [
        review["feedback"] for review in reviews if review.get("feedback")
    ]
    return {"chat_id": chat_id, "average_score": average, "feedback": feedback}
