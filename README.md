<p align="center">
  <img src="frontend/public/bab-e-khyber-gate.png" alt="Bab-e-Khyber gate" width="480">
</p>

# Hisaab Kitaab

**Ask KPRA law. Get the answer.**

Hisaab Kitaab is a question answering web app for Khyber Pakhtunkhwa sales tax on services. Ask a question in plain language and get an answer cited from the KPRA law itself, with the exact rate, deadline, or penalty calculated from a verified rate table. It is built for shop owners, freelancers, accountants, and anyone else who deals with KPRA tax.

The app is not an official KPRA website. Everything it says comes from KPRA law, and it is information, not legal advice.

Watch the trailer: [docs/trailer.mp4](docs/trailer.mp4)

## Screenshots

### Main page

![Hisaab Kitaab main page](docs/screenshots/hero.png)

### Ask a question, get a cited answer

![Chat with a real answer and sources](docs/screenshots/chat.png)

### Tax calculators

![Calculator hub](docs/screenshots/calculators.png)

### Tax calendar

![Tax calendar](docs/screenshots/calendar.png)

## Features

- **Ask with cited answers.** Every answer names the Act, the section, and the page it came from. Sources appear as cards beside the chat, and citation pills in the answer link to them.
- **Verified rate table.** 85 rows covering every serial of the Second Schedule (serials 1 to 45) plus the standard rate. Every row was checked against the Second Schedule of the KP Sales Tax on Services Act 2022, as amended by the Finance Act 2026.
- **Calculated, not AI generated.** The language model never computes a number. Tax, withholding, late return penalty, late deposit penalty, and default surcharge are all computed deterministically from the rate table and shown in a green result card.
- **5 calculators.** Tax on a service, withholding, late return penalty, late deposit penalty, and default surcharge.
- **Tax calendar.** Pay by the 15th of the month, file the return by the 18th.
- **What changed in Finance Act 2026.** 7 verified changes, each with its source.
- **Urdu toggle.** The full interface switches between English and Urdu, with proper right to left layout. Answers stay in English.
- **Dark mode.** Full dark theme.
- **Conversation history.** Chats are saved in the sidebar and can be renamed or deleted.

## Architecture

![Architecture diagram](docs/architecture.png?v=2)

The frontend is a static React app. The backend is a FastAPI server that runs the RAG pipeline and serves the API. The two are deployed separately: frontend on Vercel, backend on Render. The frontend talks to the backend through `VITE_API_URL`.

- **Retrieval:** TF-IDF over 1,102 chunks of the KPRA law. The chunks and the search index are prebuilt and ship in `rag/`, so the backend starts fast and needs no rebuild.
- **Answer generation:** Groq, model `openai/gpt-oss-120b`, grounded only on the retrieved chunks. If the Groq key is missing or the API is unreachable, the backend falls back to extractive answers quoted directly from the sources.
- **Numbers:** never from the model. Every figure comes from `rag/rate_table.py` and `rag/rate_table.json`.

## Tech stack

- Frontend: React 19, TypeScript, Vite, Tailwind CSS v4, shadcn/ui, TanStack Query
- Backend: Python 3, FastAPI, Uvicorn, SSE streaming
- RAG: scikit-learn TF-IDF, NumPy, SciPy, PyMuPDF, Groq (`openai/gpt-oss-120b`)
- Hosting: Vercel (frontend), Render (backend)

## Project structure

```
hisaab-kitaab/
  frontend/          React + Vite app (Vercel)
    src/             App, components, API client, i18n
    public/          Bab-e-Khyber gate artwork, favicon
  backend/           FastAPI app (Render)
    app.py           API routes, SSE streaming
    services.py      Ask orchestration
    schemas.py       Request and response models
    store.py         In-memory conversation store
  rag/               RAG engine and verified data
    retriever.py     TF-IDF retriever
    llm_groq.py      Groq answer generation
    rate_table.py    Deterministic calculators
    rate_table.json  85-row verified rate table
    chunks.jsonl     1,102 chunks of KPRA law
    tfidf_matrix.npz, tfidf_vectorizer.pkl
    eval.py, eval_questions.json
  clean-corpus/      16 readable KPRA law PDFs (the RAG source)
  docs/
    RAG-PLAN.md, RAG-WORKFLOW.md
    architecture.png
    screenshots/
    trailer.mp4      Launch trailer (37 seconds)
```

## Local setup

Requirements: Python 3.11+, Node.js 20+.

### 1. Backend

```bash
git clone https://github.com/ak-dreambig/hisaab-kitaab.git
cd hisaab-kitaab
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

Set your Groq key (see Environment variables below), then start the backend:

```bash
./backend/run.sh
```

The API runs at http://127.0.0.1:8000, docs at http://127.0.0.1:8000/docs.

Without a Groq key the backend still runs and answers extractively, quoting the law directly.

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

The site runs at http://127.0.0.1:5173. In dev, Vite proxies `/api` to the backend on port 8000.

To build for production:

```bash
npm run build
```

## Environment variables

| Variable | Where | Purpose |
| --- | --- | --- |
| `GROQ_API_KEY` | Backend | Groq API key for answer generation. Get a free key at https://console.groq.com/keys. Without it, answers are extractive. |
| `VITE_API_URL` | Frontend build | Origin of the deployed backend, with no trailing path, e.g. `https://hisaab-kitaab.onrender.com`. Leave unset for local dev. |

The Groq key never goes in the repo. It lives in the hosting provider's environment variables (Render dashboard for the backend). A placeholder is in `.env.example`.

## API endpoints

Base: `/api/v1`

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/health` | Status, chunk count, rate row count, Groq availability |
| POST | `/ask/stream` | Ask a question, SSE stream (sources first, then tokens) |
| POST | `/ask` | Ask a question, single JSON response |
| POST | `/calculate` | Deterministic calculation (tax, withholding, penalties, surcharge) |
| GET | `/rates` | Rate table rows, optional `?q=` search, `?limit=` |
| GET, POST | `/conversations` | List or create a conversation |
| GET, PATCH, DELETE | `/conversations/{id}` | Read, rename, or delete a conversation |

Example:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/calculate \
  -H 'Content-Type: application/json' \
  -d '{"kind": "tax", "service": "restaurant", "amount_pkr": 100000, "payment_mode": "card"}'
# Restaurant card payment: 6 percent, Rs 6,000 tax
```

## The RAG and the eval

- **Corpus:** 15 source files, 557 pages of KPRA law. 265 pages were scanned images, so they were OCRed first and rebuilt as readable PDFs with proper headings. The clean corpus is 16 documents, 568 pages, in `clean-corpus/`.
- **Chunks:** 1,102 (622 current, 200 superseded, 280 historical). Superseded law is kept but labelled, so the model never quotes repealed rates as current.
- **Retrieval:** TF-IDF beat dense embeddings in our eval (25/25 vs 21/25), so TF-IDF is the default.
- **Eval:** 25 questions, 25/25 correct answers, 25/25 top-5 recall. See `rag/eval-results.md`.
- **Rate table:** 85 rows, serials 1 to 45, every row verified against the Second Schedule (pages 70 to 98 of the consolidated Act). One genuine ambiguity is documented: legal services, serial 16(a) 5 percent vs 16(c) Rs 500 per case. See `rag/rate_table_verify.md`.

## Verified figures used in the app

- Standard rate (s.9): 15 percent. Telecom: 19.5 percent.
- Restaurants and hotels, card, wallet, or QR payment: 6 percent. Cash: 15 percent.
- Construction: 5 percent. Digital and IT services: 5 percent. Private health care: 2 percent.
- Tax period is the calendar month. Pay by the 15th, file the return by the 18th.
- Late return (Finance Act 2026, s.53): Rs 10,000 per period. Default surcharge (s.54): 24 percent per year, 36 percent for fraud, a part month counts as a full month.
- Withholding deposit head: B-02386.

## Disclaimer

Hisaab Kitaab answers from KPRA law: the KP Sales Tax on Services Act 2022, the Finance Acts, and the KPRA regulations. It is information, not legal advice, and it is not an official KPRA website. For a binding answer, consult a tax professional or the Khyber Pakhtunkhwa Revenue Authority.

## License

MIT. See [LICENSE](LICENSE). Copyright 2026 Aimal Khan.
