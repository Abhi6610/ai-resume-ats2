# ATS Resume Scorer

A web app that scores how well a resume matches a job description and returns actionable feedback. Built with FastAPI + Streamlit, using lightweight keyword matching and the Groq API for resume and job-description extraction.

## What it does

1. Upload a resume (PDF / DOC / DOCX) and paste a job description.
2. The backend parses the resume, extracts skills and experience, and compares them to the JD using keyword matching and lightweight text overlap.
3. You get an ATS score, a breakdown by category (formatting, keywords, content, skill validation, ATS compatibility), and LLM-written suggestions for what to improve.
4. Past analyses are saved to your account so you can revisit them.

## Tech stack

- **Frontend:** Streamlit
- **Backend:** FastAPI (Python)
- **Matching:** RapidFuzz keyword matching and local bag-of-words similarity
- **LLM:** Groq API (Llama 3)
- **Auth + Database:** Supabase (email/password and Google OAuth)
- **PDF report export:** WeasyPrint + Jinja2

## Project structure

```
ATS_SCORER/
├── backend/              FastAPI app, NLP services, API routes
├── frontend/             Streamlit app, views, components
├── jupyter notebooks/    Research and dataset prep (not used at runtime)
├── ml model/             Exported ML artifacts
├── requirements.txt      Combined backend + frontend dependencies
└── .env.example          Template for environment variables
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

WeasyPrint needs system libraries on Linux:

```bash
# Fedora
sudo dnf install -y cairo pango gdk-pixbuf2 libffi

# Debian / Ubuntu
sudo apt install -y libcairo2 libpango-1.0-0 libpangoft2-1.0-0 libffi-dev
```

### 3. Configure environment variables

Set these variables in a local `.env` file or in your hosting provider's secret settings:

```bash
SUPABASE_URL=...
SUPABASE_KEY=...
SUPABASE_ANON_KEY=...
SUPABASE_JWT_SECRET=...
GROQ_API_KEY=...
```

You need:

- A **Supabase** project — grab `SUPABASE_URL`, `SUPABASE_KEY` (service role), and `SUPABASE_ANON_KEY` from Project Settings → API.
- A **Groq** API key from [console.groq.com](https://console.groq.com).
- (Optional) Google OAuth set up in the Supabase dashboard if you want Google sign-in.

`SUPABASE_KEY` is the backend service-role key. Keep it private; only configure it on the backend, never in Streamlit secrets. The frontend needs only the public `SUPABASE_ANON_KEY`.

### Deploy to Render + Streamlit Community Cloud

The backend is configured as a Render Blueprint in `render.yaml`; the root `Dockerfile` installs its runtime dependencies and Linux libraries. The backend does not download or load spaCy, PyTorch, or transformer models, targeting Render's 512 MB instance. Actual peak memory still depends on PDF complexity and concurrent requests. Resume and job-description extraction still uses the configured Groq API.

1. Push this repository to GitHub.
2. In Render, create a **Blueprint** from this repository and provide the requested backend environment values: `SUPABASE_URL`, `SUPABASE_KEY`, `SUPABASE_JWT_SECRET`, `GROQ_API_KEY`, and `ALLOWED_ORIGINS`. Set `ALLOWED_ORIGINS` to the exact Streamlit app origin, such as `https://your-app.streamlit.app` (no trailing slash).
3. In Streamlit Community Cloud, create an app from this repository with `frontend/streamlit_app.py` as the entry point. The frontend's separate dependency list is in `frontend/requirements.txt`. Set the app's secrets in **Advanced settings**:

   ```toml
   [backend]
   url = "https://your-backend.onrender.com"

   [supabase]
   SUPABASE_URL = "https://your-project.supabase.co"
   SUPABASE_ANON_KEY = "your-public-anon-key"

   [google_oauth]
   redirect_uri = "https://your-app.streamlit.app"
   ```

   Replace the example URLs and key with your actual values. Configure the same Streamlit URL as an allowed redirect URL in Supabase Auth; for Google sign-in, also configure the provider and its callback URL in Supabase.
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

- **Never commit `.env` or `secrets.toml`** — they hold API keys. Both are in `.gitignore`; check before you push.
- The first run downloads the Sentence Transformer model (~80 MB). It's cached afterwards.
- If you don't have a Groq key yet, the scoring still works — only the LLM suggestions section will be empty.
- `jupyter notebooks/` and `ml model/` are for experimentation and aren't required to run the app.
