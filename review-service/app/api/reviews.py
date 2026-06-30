from fastapi import APIRouter, HTTPException, Request
from typing import Optional
from uuid import UUID
from app.services.review_service import (
    create_review,
    get_reviews,
    get_review_by_id,
    get_chat_summary,
    delete_review,
    ReviewServiceError,
)
from app.schemas.review_schema import ReviewCreate, ReviewOut

router = APIRouter()


@router.post("/reviews", response_model=ReviewOut)
async def add_review(review: ReviewCreate, request: Request):
    try:
        return await create_review(review, request.app.state.http_client)
    except ReviewServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc


@router.get("/reviews")
async def list_reviews(prompt_id: Optional[str] = None, chat_id: Optional[str] = None):
    return await get_reviews(prompt_id, chat_id)


@router.get("/reviews/{review_id}", response_model=ReviewOut)
async def get_review(review_id: UUID):
    review = await get_review_by_id(review_id)
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    return review


@router.delete("/reviews/{review_id}")
async def remove_review(review_id: UUID):
    if not await delete_review(review_id):
        raise HTTPException(status_code=404, detail="Review not found")
    return {"message": "Review deleted"}


@router.get("/reviews/chat/{chat_id}/summary")
async def chat_summary(chat_id: str):
    return await get_chat_summary(chat_id)
