from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import database, gemini_client
import json, re

router = APIRouter()

def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

JSON_SCHEMA_HINT_TEMPLATE = """
You must output ONLY valid JSON (no Markdown, no backticks, no comments, no prose).
Schema (single JSON object):
{{
  "job_title": string,
  "questions": [
    {{ "type": "technical" | "behavioral", "question": string }},
    ...
  ]
}}
Rules:
- Exactly {n} items in "questions".
- Do NOT wrap output in ```...```.
- Do NOT include any keys other than the schema above.
- Each question must be one sentence or a concise prompt (no numbering/bullets).
"""

def _strip_code_fences(s: str) -> str:
    s = s.strip()
    if s.startswith("```"):
        s = re.sub(r"^```(?:json)?\s*", "", s)
    if s.endswith("```"):
        s = re.sub(r"\s*```$", "", s)
    return s.strip()

def _extract_json(s: str):
    try:
        return json.loads(s)
    except Exception:
        pass
    try:
        s2 = _strip_code_fences(s)
        return json.loads(s2)
    except Exception:
        pass
    m = re.search(r"(\{.*\}|\[.*\])", s, flags=re.DOTALL)
    if m:
        return json.loads(_strip_code_fences(m.group(1)))
    raise ValueError("No valid JSON found")

_KEYWORDS_TECH = [
    "algorithm","complexity","design","python","java","golang","c++","performance","asynchronous",
    "database","sql","nosql","microservice","api","rest","grpc","scale","concurrency","system",
    "architecture","cache","index","transaction","consistency","kubernetes","docker"
]

def _infer_type(q: str) -> str:
    ql = q.lower()
    return "technical" if any(w in ql for w in _KEYWORDS_TECH) else "behavioral"

def _normalise_payload(job_title: str, data) -> dict:
    if isinstance(data, list):
        questions = data
    elif isinstance(data, dict):
        questions = data.get("questions", [])
        job_title = data.get("job_title", job_title)
    else:
        questions = []

    norm = []
    for item in questions:
        if not isinstance(item, dict):
            qtext = str(item).strip().strip("-*").strip()
            if not qtext:
                continue
            norm.append({"type": _infer_type(qtext), "question": qtext})
            continue

        qtext = str(item.get("question", "")).strip().strip("-*").strip()
        if not qtext:
            continue
        qtype = (item.get("type") or _infer_type(qtext)).strip().lower()
        if qtype not in ("technical", "behavioral"):
            qtype = _infer_type(qtext)
        norm.append({"type": qtype, "question": qtext})

    seen = set()
    dedup = []
    for it in norm:
        key = (it["type"], it["question"])
        if key in seen:
            continue
        seen.add(key)
        dedup.append(it)

    return {"job_title": job_title, "questions": dedup}

@router.post("/generate")
def generate_questions(body: dict, db: Session = Depends(get_db)):
    job_title = body.get("job_title")
    if not job_title:
        raise HTTPException(status_code=400, detail="job_title required")

    # desired count from client, clamp to 1..16
    try:
        desired = int(body.get("count", 8))
    except Exception:
        desired = 8
    desired = max(1, min(16, desired))

    json_schema_hint = JSON_SCHEMA_HINT_TEMPLATE.format(n=desired)
    prompt = f"""
Generate interview questions for the role: "{job_title}".
{json_schema_hint}
"""

    raw = gemini_client.generate_questions(prompt=prompt)

    try:
        data = _extract_json(raw)
        payload = _normalise_payload(job_title, data)
    except Exception:
        # fallback: split lines into plausible questions
        fallback = []
        for line in raw.splitlines():
            s = line.strip()
            if not s or s.startswith("#") or s in ["{","}","[","]",",","```","```json"]:
                continue
            s = s.strip('`"\'').strip()
            if not s or s.endswith(":"):
                continue
            fallback.append({"type": _infer_type(s), "question": s})
        payload = {"job_title": job_title, "questions": fallback}

    # Enforce the requested count
    payload["questions"] = payload["questions"][:desired]
    return payload
