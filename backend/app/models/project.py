from ..schemas.design import Design
from pydantic import Field


class Project(Design):
    title: str = Field(min_length=1, max_length=80)
    notes: str = Field(default="", max_length=1500)
