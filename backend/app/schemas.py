from typing import Literal, Optional

from pydantic import BaseModel, Field


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=80)
    owner: str = Field(..., min_length=2, max_length=60)
    category: Literal["estudo", "saude", "trabalho", "pessoal"] = "pessoal"
    priority: Literal["baixa", "media", "alta"] = "media"


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=80)
    owner: Optional[str] = Field(None, min_length=2, max_length=60)
    category: Optional[Literal["estudo", "saude", "trabalho", "pessoal"]] = None
    priority: Optional[Literal["baixa", "media", "alta"]] = None
    done: Optional[bool] = None

