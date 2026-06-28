from fastapi import APIRouter
from app.services.review_service import get_reviews, create_review

router = APIRouter()

@router.get("/reviews")
def list_reviews():
    return get_reviews()

@router.post("/reviews")
def add_review(review: dict):
    return create_review(review)