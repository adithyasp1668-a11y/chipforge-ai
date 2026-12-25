from pydantic import BaseModel, Field


class Design(BaseModel):
    name: str
    code: str = Field(max_length=12000)


class Proposal(Design):
    previous: str = Field(default="", max_length=12000)
    request: str = Field(default="", max_length=1500)
    failure: str = Field(default="", max_length=1800)
