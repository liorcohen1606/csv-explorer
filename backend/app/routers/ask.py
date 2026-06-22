"""POST /ask - free-text question about a dataset, answered via Claude."""
from fastapi import APIRouter, HTTPException

from app.models import AskRequest, AskResponse
from app.services import csv_store, llm_service

router = APIRouter()


@router.post("/ask", response_model=AskResponse)
def ask_question(payload: AskRequest) -> AskResponse:
    try:
        columns = csv_store.get_columns(payload.dataset_id)
        sample_rows = csv_store.get_sample_for_llm(payload.dataset_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Dataset not found")

    try:
        answer = llm_service.ask_about_data(
            columns=columns, rows=sample_rows, question=payload.question
        )
    except Exception as exc:
        # could be a network error, rate limit, auth issue, anything from
        # the Anthropic SDK - wrapping it as 502 (upstream failed) instead
        # of letting a raw SDK exception bubble up to the client
        raise HTTPException(
            status_code=502, detail=f"LLM request failed: {exc}"
        )

    return AskResponse(answer=answer, used_row_count=len(sample_rows))
