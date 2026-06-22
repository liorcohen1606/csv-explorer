// every fetch call to our backend lives here instead of scattered across
// components - if the base URL or error handling needs to change, this is
// the only file that needs touching.

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

async function handleResponse(res) {
  if (!res.ok) {
    // FastAPI's HTTPException returns {"detail": "..."} on errors -
    // surfacing that to the caller instead of a generic "request failed"
    let detail = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (body.detail) detail = body.detail;
    } catch {
      // response wasn't JSON, stick with the generic message
    }
    throw new Error(detail);
  }
  return res.json();
}

export async function uploadCsv(file) {
  const formData = new FormData();
  formData.append("file", file);

  const res = await fetch(`${API_BASE}/upload`, {
    method: "POST",
    body: formData,
    // no Content-Type header here on purpose - the browser sets the
    // correct multipart boundary itself when you pass a FormData body
  });
  return handleResponse(res);
}

export async function fetchRows(datasetId, { page = 1, pageSize = 25, search = "" } = {}) {
  const params = new URLSearchParams({
    dataset_id: datasetId,
    page: String(page),
    page_size: String(pageSize),
  });
  if (search) params.set("search", search);

  const res = await fetch(`${API_BASE}/rows?${params.toString()}`);
  return handleResponse(res);
}

export async function askQuestion(datasetId, question) {
  const res = await fetch(`${API_BASE}/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ dataset_id: datasetId, question }),
  });
  return handleResponse(res);
}
