from pydantic import BaseModel


class APIResponse(BaseModel):

    status: bool

    message: str

    data: dict