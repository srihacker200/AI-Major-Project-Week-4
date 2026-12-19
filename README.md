# HealthNotes AI — Medical Education Assistant

HealthNotes AI is a private, source-grounded assistant for **general medical
education**, not a diagnostic or treatment product. It combines PDF retrieval,
conversation history, and a streaming multimodal LLM interface. It supports
Groq, OpenAI, and Gemini through server-side environment configuration.

## What is included

- Account registration/login, password hashing, signed expiring auth cookies
- Per-account document, conversation, and analytics isolation
- PDF ingestion with page-aware overlapping chunks and TF-IDF retrieval
- Image input (PNG/JPEG/WebP) sent to vision-capable OpenAI/Gemini models
- Token-streaming chat with document/page citations
- Conversation history scoped to the exact source-document set
- Health-safety guardrails for emergency and personal diagnosis/dosing requests
- Prompt-injection-resistant source framing and non-answer fallback
- Document summary and five practice questions
- Per-user usage dashboard: request counts, failures, upload count, latency
- Upload size/type validation, security headers, error handling, health check
- Vercel serverless deployment configuration

Three short text-based medical education PDFs are included and added to new
accounts automatically. They are illustrative educational samples, not clinical
guidelines.

The LLM provider is configurable; Groq is the default and its configured model
supports image input. Provider model names, quotas, and pricing can change.

## Local setup

Python 3.11+ is recommended.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

python -m pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and set a secret and an LLM provider key:

```dotenv
ENVIRONMENT=development
SECRET_KEY=replace-with-a-random-secret-at-least-32-characters
DATABASE_URL=sqlite:///./data/assistant.db
DATA_DIR=./data
LLM_PROVIDER=groq
LLM_API_KEY=your-groq-api-key
LLM_MODEL=meta-llama/llama-4-scout-17b-16e-instruct
```

Groq uses an OpenAI-compatible streaming API. The default Llama 4 Scout model
supports image input; model availability and free-tier quotas can change. Check
your Groq console before use. To switch providers, set `LLM_PROVIDER=openai` or
`LLM_PROVIDER=gemini`, use the corresponding secret in `LLM_API_KEY`, and choose
a model available to your account (for example `gpt-4o-mini` or
`gemini-2.5-flash`). Provider usage may incur charges; check current pricing and
quotas. Keys stay on the server and must never be added to source control.

Run the app:

```bash
python app.py
```

Open `http://localhost:8000`, create an account with a password of at least
12 characters, then select documents and ask a question. The app does not call
an LLM until a provider key is configured. Emergency and unsupported-question
fallbacks work without an LLM key.

## Deploy on Vercel

The repo includes `api/index.py` and `vercel.json`; a live Vercel deployment
has **not** been created automatically. Connect this GitHub repository to
Vercel, then configure:

1. Use a PostgreSQL service (for example, Neon or Supabase) and set
   `DATABASE_URL` to its connection string.
2. Set `ENVIRONMENT=production`.
3. Set `SECRET_KEY` to a cryptographically random value of at least 32
   characters.
4. Set `LLM_PROVIDER=groq`, `LLM_API_KEY`, and
   `LLM_MODEL=meta-llama/llama-4-scout-17b-16e-instruct`. Use a model available
   to your Groq account; choose a vision-capable model for image questions.
5. Deploy and verify the deployment's `/healthz` endpoint.

Vercel uses the Python function at `api/index.py` and rewrites app routes to it.
The deployment uses a 60-second function limit, subject to your Vercel plan.
PDF uploads are limited to 4 MB to fit serverless request limits. Vercel and
provider credentials must be configured in their dashboards; do not commit
secrets. This repository provides deployment configuration, but you must create
the Vercel project and set up its database/provider environment variables.

## Data and privacy

Uploaded PDFs are parsed for text and page-aware chunks; the original upload is
not retained by the application. Conversation text and citations are stored in
the configured database to provide memory.
Uploaded chat images are sent to the configured model provider for inference
and are not stored by this application. Usage analytics store counts, latency,
success status, and character counts—not prompt text. Never upload identifiable
patient records to this educational project.

The app is **not HIPAA-certified** and is not a medical device. Before use with
protected health information or real clinical workflows, obtain appropriate
privacy/security, legal, clinical, and regulatory review; configure suitable
vendor agreements; add operational monitoring, backup/restore, key rotation,
abuse controls, and formal migrations.

## Testing

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

The existing Week 4 retrieval assignment artifacts are retained:
`evaluate_assistant.py`, `assignment4_evaluation.csv`, and its summary report.
The medical assistant adds focused tests for authentication primitives,
retrieval, chunk metadata, and guardrails.
