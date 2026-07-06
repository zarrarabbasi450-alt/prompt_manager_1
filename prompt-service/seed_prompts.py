
# seed_prompts.py (at project root)

import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.db.database import connect, init_database
from app.services.prompt_service import create_prompt
from app.schemas.prompt_schema import PromptCreate

init_database()
db = connect()

prompts = [
    PromptCreate(
        name="Mythical Short Story 1",
        content="Once upon a time in a hidden valley of dragons...",
        description="Start of a mythical short story",
        tags="story,mythical",
        model_target="openai/gpt-4o-mini"
    ),
    PromptCreate(
        name="Egotistical QA Expert 1",
        content="Review this code and insult the mistakes harshly...",
        description="QA expert who is never satisfied",
        tags="QA,insult",
        model_target="openai/gpt-4o-mini"
    ),
    PromptCreate(
        name="Funny Animal Adventure",
        content="Write a short adventure story about a talking cat...",
        description="Creative story prompt",
        tags="story,funny",
        model_target="openai/gpt-4o-mini"
    ),
    PromptCreate(
        name="Sci-Fi Mystery",
        content="Describe a futuristic city where robots solve crimes...",
        description="Sci-fi story prompt",
        tags="story,sci-fi",
        model_target="openai/gpt-4o-mini"
    ),
    PromptCreate(
        name="Historical Dialogue",
        content="Create a dialogue between two famous historical figures...",
        description="Historical conversation",
        tags="history,dialogue",
        model_target="openai/gpt-4o-mini"
    )
]

for p in prompts:
    create_prompt(db, p)

db.close()
print("Sample prompts added!")
