import json
from typing import Any, Dict, List
from tenacity import retry, stop_after_attempt, wait_exponential
from ..config import settings

try:
    from openai import OpenAI
except Exception:  # pragma: no cover
    OpenAI = None

class LLMClient:
    def __init__(self):
        if OpenAI is None:
            raise RuntimeError("openai package not installed")
        kwargs = {}
        if settings.OPENAI_API_BASE:
            kwargs["base_url"] = settings.OPENAI_API_BASE
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY, **kwargs)

    @retry(wait=wait_exponential(multiplier=0.5, min=1, max=8), stop=stop_after_attempt(3))
    def generate_survey(self, description: str) -> Dict[str, Any]:
        system = (
            "You are a helpful assistant that designs concise, unbiased surveys. "
            "Output strict JSON with fields: title (string) and questions (array). "
            "Each question must be an object with: type ('multiple_choice'|'rating'|'open_text'), text (string), "
            "and options (array of strings) required only when type is 'multiple_choice'. Prefer 6–10 questions."
        )
        user = f"Create a survey for this context: '{description}'. Return ONLY JSON."

        resp = self.client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=0.7,
            response_format={"type": "json_object"},
            max_tokens=800,
        )
        content = resp.choices[0].message.content
        data = json.loads(content)

        title = str(data.get("title", "Untitled Survey")).strip() or "Untitled Survey"
        raw_questions: List[dict] = data.get("questions") or []

        cleaned: List[dict] = []
        for q in raw_questions:
            qtype = q.get("type")
            text = (q.get("text") or "").strip()
            if qtype not in {"multiple_choice", "rating", "open_text"}:
                continue
            if len(text) < 3:
                continue
            item = {"type": qtype, "text": text}
            if qtype == "multiple_choice":
                opts = [str(o).strip() for o in (q.get("options") or []) if str(o).strip()]
                if not opts:
                    opts = ["Strongly disagree", "Disagree", "Neutral", "Agree", "Strongly agree"]
                item["options"] = opts
            cleaned.append(item)

        if not cleaned:
            cleaned = [
                {"type": "rating", "text": "Overall, how satisfied are you?"},
                {"type": "open_text", "text": "What can we improve?"},
            ]

        return {"title": title, "questions": cleaned}
