export const API_BASE = process.env.REACT_APP_API_BASE || "";
export const API_TOKEN = process.env.REACT_APP_API_TOKEN || "dev-token";

export async function generateSurvey(description) {
  const res = await fetch(`${API_BASE}/api/surveys/generate`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-API-TOKEN": API_TOKEN,
    },
    body: JSON.stringify({ description }),
  });
  if (!res.ok) {
    let detail = "Request failed";
    try {
      const j = await res.json();
      if (j && j.detail) detail = j.detail;
    } catch {}
    throw new Error(detail + ` (status ${res.status})`);
  }
  return await res.json();
}
