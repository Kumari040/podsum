
from typing import Literal

from pydantic import BaseModel, Field


class JobCreateRequest(BaseModel):
    url: str = Field(min_length=1)
    method: Literal["semantic", "llm", "both"] = "both"
