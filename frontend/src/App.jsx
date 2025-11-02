import React, { useMemo, useState, useEffect } from "react";
import axios from "axios";

const backendUrl = import.meta.env.VITE_BACKEND_URL || "http://localhost:8000";

/* ---------- UI helpers ---------- */
function Spinner() {
  return (
    <svg className="h-5 w-5 animate-spin" viewBox="0 0 24 24" aria-hidden="true">
      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z" />
    </svg>
  );
}
function Badge({ children, tone = "indigo" }) {
  const color =
    tone === "indigo"
      ? "bg-indigo-100 text-indigo-700 dark:bg-indigo-900/40 dark:text-indigo-300"
      : "bg-emerald-100 text-emerald-700 dark:bg-emerald-900/40 dark:text-emerald-300";
  return (
    <span className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium ${color}`}>
      {children}
    </span>
  );
}
function Card({ children }) {
  return (
    <div className="rounded-xl border border-gray-200 bg-white p-4 shadow-sm dark:border-gray-800 dark:bg-gray-900">
      {children}
    </div>
  );
}

/* ---------- text cleaning ---------- */
const clean = (s) =>
  String(s ?? "")
    // strip fenced code blocks if any
    .replace(/^```(?:json)?\s*/i, "")
    .replace(/\s*```$/i, "")
    // strip surrounding quotes/backticks
    .replace(/^["'`]+|["'`]+$/g, "")
    // trim bullets / leading punctuation
    .replace(/^\s*[-*]\s*/, "")
    .trim();

/* ---------- component ---------- */
export default function App() {
  const [jobTitle, setJobTitle] = useState("");
  const [count, setCount] = useState(8);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [questions, setQuestions] = useState([]);

  const canSubmit = useMemo(() => jobTitle.trim().length > 1 && !loading, [jobTitle, loading]);

// send count with the request
const generate = async () => {
  setLoading(true);
  setError("");
  setQuestions([]);
  try {
    const res = await axios.post(`${backendUrl}/api/questions/generate`, {
      job_title: jobTitle,
      count
    });
    const raw = Array.isArray(res.data?.questions) ? res.data.questions : [];

    // normalise + clean (same cleaning helper you already have)
    const cleaned = raw
      .map((q) => {
        const qText = clean(q?.question);
        let qType = String(q?.type || "").toLowerCase();
        if (qType !== "technical" && qType !== "behavioral") {
          const techHints = [
            "algorithm","complexity","design","python","java","golang","c++","performance","asynchronous",
            "database","sql","nosql","microservice","api","rest","grpc","scale","concurrency","system",
            "architecture","cache","index","transaction","consistency","kubernetes","docker"
          ];
          qType = techHints.some((w) => qText.toLowerCase().includes(w)) ? "technical" : "behavioral";
        }
        return { type: qType, question: qText, difficulty: q?.difficulty };
      })
      .filter((q) => q.question && !["{", "}", ",", "[", "]"].includes(q.question));

    // backend already tries to give exactly `count`, still cap on UI just in case
    setQuestions(cleaned.slice(0, count));
  } catch (err) {
    setError(err?.response?.data?.detail || err.message || "Failed to generate questions");
  } finally {
    setLoading(false);
  }
};


  const copyAll = async () => {
    const text = questions.map((q, i) => `${i + 1}. [${q.type}] ${q.question}`).join("\n");
    await navigator.clipboard.writeText(text);
    alert("Copied to clipboard.");
  };

  const exportJSON = () => {
    const blob = new Blob([JSON.stringify({ job_title: jobTitle, questions }, null, 2)], {
      type: "application/json"
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `questions_${jobTitle.replace(/\s+/g, "_").toLowerCase()}.json`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  };

  const toggleTheme = () => {
    const html = document.documentElement;
    html.classList.toggle("dark");
    localStorage.setItem("theme", html.classList.contains("dark") ? "dark" : "light");
  };

  useEffect(() => {
    const saved = localStorage.getItem("theme");
    const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    const enableDark = saved ? saved === "dark" : prefersDark;
    document.documentElement.classList.toggle("dark", enableDark);
  }, []);

  return (
    <div className="min-h-screen">
      {/* Header */}
      <header className="sticky top-0 z-10 border-b border-gray-200/70 bg-white/80 backdrop-blur-sm dark:border-gray-800/70 dark:bg-gray-950/70">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-3">
          <h1 className="text-lg font-semibold tracking-tight">LLM Interview Prep</h1>
          <div className="flex items-center gap-2">
            <button
              onClick={toggleTheme}
              className="rounded-lg border border-gray-200 bg-white px-3 py-1.5 text-sm hover:bg-gray-50 dark:border-gray-800 dark:bg-gray-900 dark:hover:bg-gray-800"
            >
              Toggle Theme
            </button>
            <a
              href="http://localhost:8000/docs"
              target="_blank"
              rel="noreferrer"
              className="rounded-lg border border-gray-200 bg-white px-3 py-1.5 text-sm hover:bg-gray-50 dark:border-gray-800 dark:bg-gray-900 dark:hover:bg-gray-800"
            >
              API Docs
            </a>
          </div>
        </div>
      </header>

      {/* Main */}
      <main className="mx-auto max-w-5xl px-4 py-8">
        {/* Form card */}
        <Card>
          <div className="flex flex-col gap-4">
            <div>
              <label className="mb-2 block text-sm font-medium">Job title</label>
              <input
                value={jobTitle}
                onChange={(e) => setJobTitle(e.target.value)}
                placeholder="e.g., Backend Developer"
                className="w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200 dark:border-gray-700 dark:bg-gray-950"
              />
            </div>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div>
                <label className="mb-2 block text-sm font-medium">How many questions to display</label>
                <div className="flex items-center gap-3">
                  <input
                    type="range"
                    min={4}
                    max={16}
                    value={count}
                    onChange={(e) => setCount(parseInt(e.target.value))}
                    className="w-full"
                  />
                  <span className="w-10 text-center text-sm tabular-nums">{count}</span>
                </div>
              </div>
              <div className="flex items-end justify-end">
                <button
                  onClick={generate}
                  disabled={!canSubmit}
                  className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-60"
                >
                  {loading && <Spinner />}
                  {loading ? "Generating..." : "Generate"}
                </button>
              </div>
            </div>

            {error && (
              <div className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700 dark:border-red-900/60 dark:bg-red-950">
                {error}
              </div>
            )}
          </div>
        </Card>

        {/* Results header & actions */}
        <div className="mt-6 flex items-center justify-between">
          <h2 className="text-base font-semibold tracking-tight">Results</h2>
          <div className="flex gap-2">
            <button
              onClick={copyAll}
              disabled={questions.length === 0}
              className="rounded-lg border border-gray-200 bg-white px-3 py-1.5 text-sm hover:bg-gray-50 disabled:opacity-50 dark:border-gray-800 dark:bg-gray-900"
            >
              Copy All
            </button>
            <button
              onClick={exportJSON}
              disabled={questions.length === 0}
              className="rounded-lg border border-gray-200 bg-white px-3 py-1.5 text-sm hover:bg-gray-50 disabled:opacity-50 dark:border-gray-800 dark:bg-gray-900"
            >
              Export JSON
            </button>
          </div>
        </div>

        {/* Results grid */}
        <div className="mt-3 grid grid-cols-1 gap-3 md:grid-cols-2">
          {loading &&
            Array.from({ length: count }).map((_, i) => (
              <div key={i} className="animate-pulse rounded-xl border border-gray-200 bg-white p-4 dark:border-gray-800 dark:bg-gray-900">
                <div className="mb-3 h-3 w-24 rounded bg-gray-200 dark:bg-gray-800"></div>
                <div className="h-4 w-full rounded bg-gray-200 dark:bg-gray-800"></div>
                <div className="mt-2 h-4 w-5/6 rounded bg-gray-200 dark:bg-gray-800"></div>
              </div>
            ))}

          {!loading &&
            questions.map((q, idx) => (
              <Card key={idx}>
                <div className="mb-2 flex items-center justify-between gap-2">
                  <Badge tone={q.type?.toLowerCase() === "technical" ? "indigo" : "emerald"}>
                    {q.type || "unknown"}
                  </Badge>
                  {typeof q.difficulty === "number" && (
                    <span className="text-xs text-gray-500 dark:text-gray-400">Difficulty: {q.difficulty}</span>
                  )}
                </div>
                <p className="text-sm leading-relaxed">{q.question}</p>
              </Card>
            ))}
        </div>
      </main>

      {/* Footer */}
      <footer className="mx-auto max-w-5xl px-4 py-8 text-center text-xs text-gray-500 dark:text-gray-400">
        Built with FastAPI, PostgreSQL, and Gemini. For demo use only.
      </footer>
    </div>
  );
}
