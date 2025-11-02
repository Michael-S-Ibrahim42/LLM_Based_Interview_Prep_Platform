from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import Base, engine
from .routes import questions

app = FastAPI(title="LLM Interview Prep API")

# --- CORS (allow the frontend on :3000) ---
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,      # or ["*"] for quick dev
    allow_credentials=True,
    allow_methods=["*"],        # includes handling OPTIONS
    allow_headers=["*"],
)
# ------------------------------------------

# Dev convenience; use Alembic for production
Base.metadata.create_all(bind=engine)

app.include_router(questions.router, prefix="/api/questions", tags=["questions"])

@app.get("/api/health")
def health():
    return {"status": "ok"}
