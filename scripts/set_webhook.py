from __future__ import annotations

import os
import sys

from dotenv import load_dotenv

# Ensure local imports work when run as script
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.d360 import D360Client  # noqa: E402


def main() -> int:
    load_dotenv()

    api_key = (os.getenv("D360_API_KEY") or "").strip()
    base_url = (os.getenv("D360_BASE_URL") or "https://waba-sandbox.360dialog.io/v1").strip()
    public_url = (os.getenv("PUBLIC_WEBHOOK_URL") or "").strip().rstrip("/")

    if not api_key:
        print("ERROR: D360_API_KEY is missing in .env")
        return 2
    if not public_url:
        print("ERROR: PUBLIC_WEBHOOK_URL is missing in .env (set it to your cloudflared https URL)")
        return 2

    webhook_url = f"{public_url}/webhook"
    print(f"Registering webhook: {webhook_url}")

    client = D360Client(api_key=api_key, base_url=base_url)
    r = client.set_webhook(webhook_url=webhook_url)

    print(f"Status: {r.status_code}")
    print(r.text)
    return 0 if 200 <= r.status_code < 300 else 1


if __name__ == "__main__":
    raise SystemExit(main())
