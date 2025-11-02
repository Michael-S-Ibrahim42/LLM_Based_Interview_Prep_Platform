# 📘 LLM Interview Prep Platform

## 📌 Short Project Summary

This project is an **AI-powered interview preparation tool** that generates **technical and behavioral interview questions** based on a job title. Users can:

- Generate questions using **Google Gemini**
- Rate questions (`easy / medium / hard`)
- Pin questions to highlight importance
- Save, load, and delete question sets
- View usage statistics
- Export or copy questions
- Switch between light & dark themes

### Tech stack:

- **FastAPI** backend
- **React (Vite + Tailwind)** frontend
- **PostgreSQL** database
- **Docker Compose**
- **Gemini API**

---

## 🚀 Getting Started (Installation)

### 1️⃣ Accessing project

```bash
cd llm-interview-prep
```
### 2️⃣ Create .env
```bash
touch .env
```
Update the .env file:
```bash
GEMINI_API_KEY=your_api_key_here
DATABASE_URL=postgresql://postgres:postgres@db:5432/postgres
VITE_BACKEND_URL=http://localhost:8000
```
### 3️⃣ Run with Docker
```bash
docker compose up --build
```
## ▶️ Running the App
| Component   | URL                                                      |
| ----------- | -------------------------------------------------------- |
| Frontend UI | [http://localhost:3000](http://localhost:3000)           |
| Backend API | [http://localhost:8000](http://localhost:8000)           |
| API Docs    | [http://localhost:8000/docs](http://localhost:8000/docs) |
Workflow
1. Enter a job title
2. Generate questions
3. Rate & pin questions
4. Save the question set
5. Load saved sets any time
6. Export or copy the results

## 🔌 API Routes
| Method | Route                     | Description                  |
| ------ | ------------------------- | ---------------------------- |
| GET    | `/api/health`             | Health check                 |
| POST   | `/api/questions/generate` | Generate interview questions |
| POST   | `/api/questions`          | Save a question set          |
| GET    | `/api/questions`          | List saved sets              |
| DELETE | `/api/questions/{id}`     | Delete saved set             |
| PUT    | `/api/questions/{id}`     | Update existing set          |

### Example: Generate Questions Request
```
{
  "job_title": "Backend Developer",
  "count": 8
}
```
### Example Response
```
{
  "questions": [
    {
      "type": "technical",
      "question": "Explain microservices architecture.",
      "rating": null,
      "flagged": false
    }
  ]
}
```
## 🧠 Frontend Overview
| Technology   | Purpose           |
| ------------ | ----------------- |
| React + Vite | UI                |
| TailwindCSS  | Styling           |
| Axios        | API requests      |
| LocalStorage | Theme persistence |
Features include:
* Clean UI
* Rating dropdown
* 📌 Pin questions
* Copy to clipboard
* Export JSON
* Saved sets panel
* Stats summary
## 🛠 Backend Overview
| Technology | Purpose                 |
| ---------- | ----------------------- |
| FastAPI    | REST API                |
| SQLAlchemy | ORM                     |
| Pydantic   | Data validation         |
| PostgreSQL | Database                |
| Docker     | Environment             |
| Gemini API | LLM question generation |
## 🗄 Database Schema
Table: qa_sets
| Column     | Type                          |
| ---------- | ----------------------------- |
| id         | Integer (primary key)         |
| name       | Text (optional)               |
| job_title  | Text                          |
| data       | JSONB (stores question array) |
| created_at | Timestamp                     |
### Question JSON Structure
```
{
  "type": "technical",
  "question": "Explain ACID properties.",
  "rating": "medium",
  "flagged": true
}
```
## 🤝 Gemini Integration

* Uses Gemini-Pro
* Backend enforces structured JSON response
* Output is sanitized for formatting issues
Get API key: https://aistudio.google.com/
Add to .env:
```
GEMINI_API_KEY=your_key_here
```
## ⚠️ Limitations
| Area              | Note                                    |
| ----------------- | --------------------------------------- |
| No authentication | Local usage only                        |
| LLM may misformat | Backend sanitizes JSON                  |
| Desktop-optimized | Mobile supported but not primary target |
