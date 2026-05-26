from pydantic import BaseModel
from pydantic import Field


class QuestionRequest(BaseModel):

    question: str = Field(
    min_length=3,
    max_length=2000
)