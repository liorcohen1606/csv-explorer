"""GET /rows - paginated, searchable rows for a dataset."""
from fastapi import APIRouter, HTTPException, Query

from app.models import RowsResponse
from app.services import csv_store

router = APIRouter()


@router.get("/rows", response_model=RowsResponse)
def get_rows(
    dataset_id: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=200),  # cap so nobody can just pull the whole table in one request
    search: str | None = Query(None, max_length=200),
) -> RowsResponse:
    try:
        rows, total = csv_store.get_rows(
            dataset_id, page=page, page_size=page_size, search=search
        )
    except KeyError:
        raise HTTPException(status_code=404, detail="Dataset not found")

    return RowsResponse(rows=rows, total=total, page=page, page_size=page_size)
