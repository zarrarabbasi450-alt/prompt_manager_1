import json
import os
from app.models.review_model import Review

REVIEWS_FILE = "reviews/sample_review.json"
os.makedirs("reviews", exist_ok=True)
if not os.path.exists(REVIEWS_FILE):
    with open(REVIEWS_FILE, "w") as f:
        json.dump([], f)

def get_reviews():
    with open(REVIEWS_FILE) as f:
        return json.load(f)

def create_review(data):
    review = Review(**data)
    reviews = get_reviews()
    reviews.append(review.__dict__)
    with open(REVIEWS_FILE, "w") as f:
        json.dump(reviews, f, default=str)
    return review