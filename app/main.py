from __future__ import annotations

import os
from typing import Any, Dict, Optional, Tuple

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from .bot import route_message
from .d360 import D360Client

load_dotenv()

PORT = int(os.getenv("PORT", "8000"))
D360_API_KEY = os.getenv("D360_API_KEY", "").strip()
D360_BASE_URL = os.getenv("D360_BASE_URL", "https://waba-sandbox.360dialog.io/v1").strip()

app = FastAPI(title="360dialog Sandbox Chatbot (Python)")


def _safe_log(obj: Any) -> None:
    """
    Print webhook data without dumping potentially huge content.
    """
    try:
        import json

        txt = json.dumps(obj, ensure_ascii=False)
        if len(txt) > 2000:
            txt = txt[:2000] + "…(truncated)"
        print(txt)
    except Exception:
        print(repr(obj))


def extract_inbound_text(payload: Dict[str, Any]) -> Optional[Tuple[str, str]]:
    """
    Extract (from_number, text_body) from a typical WhatsApp webhook payload.
    Handles common WABA shapes:
      entry[].changes[].value.messages[0].text.body
    Returns None if it's not a user message event (e.g. statuses).
    """
    entry = payload.get("entry") or []
    for e in entry:
        changes = e.get("changes") or []
        for c in changes:
            value = (c.get("value") or {})
            messages = value.get("messages") or []
            for m in messages:
                from_number = m.get("from")
                msg_type = m.get("type")
                if msg_type == "text":
                    text_obj = m.get("text") or {}
                    body = text_obj.get("body") or ""
                    if from_number and body is not None:
                        return from_number, body
                # You can extend here for other types (image, interactive, etc.)
    return None


@app.get("/health")
def health() -> Dict[str, Any]:
    return {"ok": True}


@app.post("/webhook")
async def webhook(request: Request) -> JSONResponse:
    """
    Receives inbound messages from 360dialog sandbox.
    Replies using the sandbox /messages endpoint.
    """
    payload = await request.json()
    print("[webhook] inbound:")
    _safe_log(payload)

    extracted = extract_inbound_text(payload)
    if not extracted:
        # Often statuses or delivery receipts; acknowledge to avoid retries.
        return JSONResponse({"ok": True, "ignored": True})

    from_number, inbound_text = extracted
    print(f"[webhook] message from={from_number} text={inbound_text!r}")

    response = route_message(inbound_text)

    if not D360_API_KEY:
        print("[error] D360_API_KEY is missing. Cannot send reply.")
        return JSONResponse({"ok": False, "error": "Missing D360_API_KEY"}, status_code=500)

    client = D360Client(api_key=D360_API_KEY, base_url=D360_BASE_URL)
    try:
        r = client.send_text(to=from_number, body=response.text)
        print(f"[send] status={r.status_code} body={r.text[:500]}")
        ok = 200 <= r.status_code < 300
        return JSONResponse({"ok": ok})
    except Exception as ex:
        print(f"[send] exception: {ex!r}")
        return JSONResponse({"ok": False, "error": "Failed to send message"}, status_code=500)
