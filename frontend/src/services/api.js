const API_BASE = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api";

async function parseError(response, fallback) {
  try {
    const data = await response.json();
    if (typeof data?.detail === "string" && data.detail.trim()) {
      return data.detail;
    }
  } catch {
    // ignore JSON parse errors
  }
  return fallback;
}

export async function fetchSymptoms() {
  const res = await fetch(`${API_BASE}/symptoms`);
  if (!res.ok) return [];
  return res.json();
}

export async function predictConditions(symptoms) {
  try {
    const res = await fetch(`${API_BASE}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ symptoms }),
    });
    if (!res.ok) {
      const msg = await parseError(
        res,
        "Unable to predict conditions at this time"
      );
      throw new Error(msg);
    }
    return res.json();
  } catch (err) {
    if (err instanceof TypeError) {
      throw new Error("Unable to predict conditions at this time");
    }
    throw err;
  }
}

export async function fetchSavedResults() {
  const res = await fetch(`${API_BASE}/results`);
  if (!res.ok) throw new Error("Failed to load saved results.");
  return res.json();
}

export async function saveResult(payload) {
  const res = await fetch(`${API_BASE}/results`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error("Failed to save results.");
  return res.json();
}

export async function deleteSavedResult(id) {
  const res = await fetch(`${API_BASE}/results/${id}`, { method: "DELETE" });
  if (!res.ok) throw new Error("Failed to delete result.");
}