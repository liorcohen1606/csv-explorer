"""POST /upload - parse a CSV and store it."""
import io
import pandas as pd
from fastapi import APIRouter, UploadFile, File, HTTPException

from app.models import UploadResponse
from app.services import csv_store

router = APIRouter()

MAX_FILE_SIZE_MB = 10
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024


@router.post("/upload", response_model=UploadResponse)
async def upload_csv(file: UploadFile = File(...)) -> UploadResponse:
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="File must be a .csv")

    raw_bytes = await file.read()
    if len(raw_bytes) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=400,
            detail=f"File too large (max {MAX_FILE_SIZE_MB}MB)",
        )
    if len(raw_bytes) == 0:
        raise HTTPException(status_code=400, detail="File is empty")

    try:
        df = pd.read_csv(io.BytesIO(raw_bytes))
    except Exception as exc:
        # pandas throws a bunch of different exception types for bad CSVs
        # (ParserError, EmptyDataError, encoding issues...) - catching
        # broadly here and turning it into one clean 400 instead of letting
        # a 500 with a python stack trace leak to the client
        raise HTTPException(
            status_code=400, detail=f"Could not parse CSV: {exc}"
        )

    if df.empty:
        raise HTTPException(status_code=400, detail="CSV has no rows")

    dataset_id = csv_store.create_dataset(df)
    preview_rows = df.head(5).to_dict(orient="records")

    return UploadResponse(
        dataset_id=dataset_id,
        columns=list(df.columns),
        row_count=len(df),
        preview=preview_rows,
    )
