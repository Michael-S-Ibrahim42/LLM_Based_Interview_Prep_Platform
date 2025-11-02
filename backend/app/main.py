from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import Base, engine
from .routes import questions as gen_questions
from .routes import questions_sets

app = FastAPI(title="LLM Interview Prep API")

origins = ["http://localhost:3000", "http://127.0.0.1:3000"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

# ✅ Mount with the prefix so /api/questions/generate exists
app.include_router(gen_questions.router, prefix="/api/questions", tags=["generate"])

# CRUD + stats already define absolute paths starting with /api
app.include_router(questions_sets.router)

@app.get("/api/health")
def health():
    return {"status": "ok"}
