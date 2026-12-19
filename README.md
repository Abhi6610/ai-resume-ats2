# ATS Resume Scorer

A web app that scores how well a resume matches a job description and returns actionable feedback. Built with FastAPI + Streamlit, using lightweight keyword matching and the Groq API for resume and job-description extraction.

## What it does

1. Upload a resume (PDF / DOC / DOCX) and paste a job description.
2. The backend parses the resume, extracts skills and experience, and compares them to the JD using keyword matching and lightweight text overlap.
3. You get an ATS score, a breakdown by category (formatting, keywords, content, skill validation, ATS compatibility), and LLM-written suggestions for what to improve.
4. Results stay in the current browser session; no account or analysis history is stored.

## Tech stack

- **Frontend:** Streamlit
- **Backend:** FastAPI (Python)
- **Matching:** RapidFuzz keyword matching and local bag-of-words similarity
- **LLM:** Groq API (Llama 3)
- **Storage:** No account system or persistent analysis storage
- **PDF report export:** ReportLab + Jinja2

## Project structure

```
ATS_SCORER/
├── backend/              FastAPI app, NLP services, API routes
├── frontend/             Streamlit app, views, components
├── jupyter notebooks/    Research and dataset prep (not used at runtime)
├── ml model/             Exported ML artifacts
└── requirements.txt      Combined backend + frontend dependencies
```

## Setup

### 1. Clone and create a virtual environment

```bash
git clone <repo-url>
cd ATS_SCORER
python -m venv venv
source venv/bin/activate         # Windows: venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Set the Groq API key in a local `.env` file or in your hosting provider's secret settings:

```bash
GROQ_API_KEY=...
```

Get a **Groq** API key from [console.groq.com](https://console.groq.com). Resume parsing requires this key. Analyses are not saved after the current Streamlit session.

### Deploy to Render + Streamlit Community Cloud

The backend is configured as a Render Blueprint in `render.yaml`; the root `Dockerfile` installs its runtime dependencies and Linux libraries. The backend does not download or load spaCy, PyTorch, or transformer models, targeting Render's 512 MB instance. Actual peak memory still depends on PDF complexity and concurrent requests. Resume and job-description extraction still uses the configured Groq API.

1. Push this repository to GitHub.
2. In Render, create a **Blueprint** from this repository and provide `GROQ_API_KEY` and `ALLOWED_ORIGINS`. Set `ALLOWED_ORIGINS` to the exact Streamlit app origin, such as `https://your-app.streamlit.app` (no trailing slash).
3. In Streamlit Community Cloud, create an app from this repository with `frontend/streamlit_app.py` as the entry point. The frontend's separate dependency list is in `frontend/requirements.txt`. Set the backend URL in **Advanced settings**:

   ```toml
   [backend]
   url = "https://your-backend.onrender.com"
   ```

   Replace the example URL with your Render backend URL.
4. Once Streamlit provides the app URL, set that URL as Render's `ALLOWED_ORIGINS` and redeploy the backend if needed.

The backend uses lexical rather than transformer-based semantic similarity to avoid the memory cost of loading local NLP models. This keeps deployments small but may produce less nuanced resume/JD similarity results; the legacy `semantic_similarity` API field now contains text-overlap similarity.

### 4. Run the backend

From the project root:

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

The API is now at `http://localhost:8000`.

### 5. Run the frontend

In a new terminal (with the venv activated):

```bash
streamlit run frontend/streamlit_app.py
```

The app opens at `http://localhost:8501`.

## Notes for students

- **Never commit `.env` or provider secrets** — they may contain API keys.
- A Groq API key is required to parse resumes and job descriptions.
- Resume text is sent to Groq for parsing. Analyses are kept only in the current Streamlit session and are not saved to a database.
- `jupyter notebooks/` and `ml model/` are for experimentation and aren't required to run the app.
