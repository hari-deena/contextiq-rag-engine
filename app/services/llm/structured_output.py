from pydantic import BaseModel


class AnswerResponse(BaseModel):

    answer: str

    confidence: float

    sources: list