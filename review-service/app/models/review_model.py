from datetime import datetime

class Review:
    def __init__(self, prompt_id: int, reviewer_name: str, score: int, feedback: str):
        self.id = int(datetime.utcnow().timestamp() * 1000)  # simple unique ID
        self.prompt_id = prompt_id
        self.reviewer_name = reviewer_name
        self.score = score
        self.feedback = feedback
        self.created_at = datetime.utcnow()