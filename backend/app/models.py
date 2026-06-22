"""
API request/response shapes. Defining these explicitly means FastAPI
validates incoming data automatically, auto-generates the /docs page,
and we get type hints everywhere instead of passing raw dicts around.
"""
from pydantic import BaseModel, Field
from typing import Any


# ---------- /upload ----------

class UploadResponse(BaseModel):
    dataset_id: str = Field(..., description="Unique id for this uploaded dataset")
    columns: list[str]
    row_count: int
    preview: list[dict[str, Any]] = Field(
        default_factory=list, description="First few rows, for immediate UI feedback"
    )


# ---------- /rows ----------

class RowsResponse(BaseModel):
    rows: list[dict[str, Any]]
    total: int          # matches the filter, before pagination is applied
    page: int
    page_size: int


# ---------- /ask ----------

class AskRequest(BaseModel):
    dataset_id: str
    question: str = Field(..., min_length=1, max_length=500)


class AskResponse(BaseModel):
    answer: str
    used_row_count: int = Field(
        ..., description="How many rows were sent to the LLM as context"
    )
