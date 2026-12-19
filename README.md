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
- Docker/Railway deployment configuration

Three short text-based medical education PDFs are included and added to new
accounts automatically. They are illustrative educational samples, not clinical
guidelines.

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

## Cloud deployment on Railway

The repo includes `Dockerfile` and `railway.toml`; a deployment has **not**
been created automatically. In Railway:

1. Create a project from this GitHub repository and deploy from the Dockerfile.
2. Add a PostgreSQL service and set `DATABASE_URL` to its Railway reference.
3. Add a persistent volume mounted at `/data`.
4. Set `DATA_DIR=/data`, `ENVIRONMENT=production`, and a random `SECRET_KEY`
   (at least 32 characters).
5. Set `LLM_PROVIDER`, `LLM_API_KEY`, and `LLM_MODEL` as Railway variables.
6. Deploy and verify `/healthz`.

The service uses Railway's injected `PORT`. For another host, build the
Dockerfile and provide equivalent environment variables, persistent storage,
and PostgreSQL.

## Data and privacy

Uploaded PDFs are stored on the configured persistent filesystem. Conversation
text and citations are stored in the configured database to provide memory.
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
