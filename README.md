# 360dialog Sandbox WhatsApp Chatbot (Python + FastAPI)

A small, clear WhatsApp chatbot for the **360dialog WABA Messaging Sandbox**, implemented in **Python**.

It:
- Receives inbound WhatsApp messages via a **webhook** (`POST /webhook`)
- Replies by calling the **sandbox send message endpoint**
- Uses **cloudflared** to expose your local server over HTTPS

---

## Prerequisites

- Python 3.10+ (3.11 recommended)
- A 360dialog sandbox API key (you obtain it by messaging **START** to the sandbox number)
- `cloudflared` installed

> Tip: If you don't have cloudflared, install it from Cloudflare docs for your OS.

---

## 1) Get your Sandbox API key

1. In WhatsApp, message: **551146733492**
2. Send: **START**
3. You will receive a message containing your **Sandbox API Key**

---

## 2) Setup the project

### 2.1 Create a virtual environment

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
```

### 2.2 Install dependencies

```bash
pip install -r requirements.txt
```

### 2.3 Create your `.env`

```bash
cp .env.example .env
```

Edit `.env` and set:

- `D360_API_KEY` = the sandbox API key you received
- `D360_TO_NUMBER` = **your** WhatsApp number (international format, e.g. 14155552671)
- `PORT` = keep `3000` unless you want another port

You will set `PUBLIC_WEBHOOK_URL` after starting the tunnel.

---

## 3) Run the server locally

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 3000 --reload
```

Health check:

```bash
curl http://localhost:3000/health
```

---

## 4) Expose your server using cloudflared

Open a **new terminal** (leave the server running), then:

```bash
cloudflared tunnel --url http://localhost:3000
```

cloudflared will print a public HTTPS URL like:

`https://something.trycloudflare.com`

Copy that URL.

---

## 5) Set `PUBLIC_WEBHOOK_URL` and register the webhook

### 5.1 Update `.env`

```env
PUBLIC_WEBHOOK_URL=https://something.trycloudflare.com
```

Your webhook endpoint becomes:

`https://something.trycloudflare.com/webhook`

### 5.2 Register webhook with the sandbox

```bash
python scripts/set_webhook.py
```

---

## 6) Test the bot

Message the sandbox number again and try:

- `hi`
- `help`
- `time`
- `joke`
- `echo hello there`

---

## Troubleshooting

### No reply?
Check in this order:

1. Is the FastAPI server running?
2. Is cloudflared still running (same terminal)?
3. Did your cloudflared URL change? If yes:
   - update `PUBLIC_WEBHOOK_URL` in `.env`
   - re-run `python scripts/set_webhook.py`
4. Is `D360_API_KEY` correct (from the START message)?

### See logs
The server prints:
- inbound webhook content (sanitized)
- what it decided to reply
- the response from the 360dialog send endpoint

---

## Project structure

- `app/main.py` – FastAPI server + webhook handler
- `app/bot.py` – simple command router
- `app/d360.py` – helper to call 360dialog sandbox APIs
- `scripts/set_webhook.py` – registers your webhook URL with the sandbox
