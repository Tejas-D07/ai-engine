# VaniPulse AI (Rupeezy) — Responsive Website + Voice + Chat

This repo contains:

- A **FastAPI backend** (`server.py`) that wraps your existing AI logic in `ai-engine/`
- A modern **responsive React site** (`web/`) with **chat + voice input/output**
- **RM handoff** via WhatsApp link generation
- **WhatsApp-to-broker** “click-to-chat” that forwards the lead’s number instantly (user taps Send)

## Run locally

### 1) Backend

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Optional (recommended): configure broker + RMs
export RM_DIRECTORY_JSON='[
  {"name":"RM A","phone":"+919800000001","whatsapp":"+919800000001"},
  {"name":"RM B","phone":"+919800000002","whatsapp":"+919800000002"}
]'

uvicorn server:app --host 0.0.0.0 --port 8000 --reload
```

### 2) Frontend (dev mode)

```bash
cd web
npm install

# Broker number digits only, e.g. 9198XXXXXXXX
echo 'VITE_BROKER_WHATSAPP_DIGITS=919999999999' > .env.local

npm run dev
```

Open `http://localhost:5173`.

## Single “real-world” deploy (one service)

Build the frontend and let FastAPI serve it:

```bash
cd web
npm install
npm run build
cd ..
uvicorn server:app --host 0.0.0.0 --port 8000
```

Then open `http://localhost:8000`.

## WhatsApp behavior (important)

Websites **cannot automatically read a visitor’s phone number**. For “direct the potential client’s number to the broker immediately”, the
reliable approach is:

1. Lead enters their number in the form
2. The site opens WhatsApp to the broker with the lead’s number prefilled
3. Lead taps **Send** (explicit consent)

## Environment variables

- `RM_DIRECTORY_JSON`: JSON array of RMs (see above). Used by `/api/connect-rm`.
- `CORS_ORIGIN`: optional; defaults to `*`.

