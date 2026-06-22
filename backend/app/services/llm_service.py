"""
Only file that talks to Claude. If we ever swap providers (OpenAI, Gemini,
whatever), this is the only place that needs to change.
"""
import os
import json
from anthropic import Anthropic

_client: Anthropic | None = None


def _get_client() -> Anthropic:
    # lazy singleton - the SDK reads ANTHROPIC_API_KEY from env on its own,
    # we never touch the key directly anywhere in our code
    global _client
    if _client is None:
        _client = Anthropic()
    return _client


SYSTEM_PROMPT = """You are a data analyst assistant embedded in a CSV \
explorer tool. You will be given:
1. The column names of a dataset
2. A sample of rows from that dataset (NOT necessarily all rows)
3. A user's natural-language question about the data

Answer the question as accurately as possible using ONLY the data \
provided. If the sample doesn't contain enough information to fully \
answer (e.g. the user asks for an exact total over a dataset larger \
than the sample), say so explicitly and give your best estimate or \
explain what additional context would be needed. Never invent data \
that isn't in the sample. Keep answers concise (2-4 sentences) unless \
the question requires a list or breakdown.

Reply in the same language the question was asked in. Respond in \
plain text only - no markdown formatting (no #, **, -, or bullet \
list syntax), since your answer is displayed as plain text in the UI."""


def ask_about_data(
    columns: list[str], rows: list[dict], question: str
) -> str:
    """Send the sample + question to Claude, get back a plain text answer.

    Using JSON for the context instead of e.g. a markdown table because it
    keeps types unambiguous (numbers stay numbers) - matters for stuff like
    "what's the average of column X".
    """
    client = _get_client()

    context = {
        "columns": columns,
        "row_count_in_sample": len(rows),
        "sample_rows": rows,
    }

    user_message = (
        f"Dataset context (JSON):\n{json.dumps(context, default=str)}\n\n"
        f"Question: {question}"
    )

    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=500,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )

    # content is a list of blocks - usually just one text block for a
    # plain reply, but joining defensively in case that ever changes
    return "".join(
        block.text for block in response.content if block.type == "text"
    ).strip()
