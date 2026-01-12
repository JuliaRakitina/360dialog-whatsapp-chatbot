from __future__ import annotations

import json
import os
from typing import Any, Dict, Optional

import requests


class D360Client:
    """
    Minimal client for the 360dialog WABA Sandbox API.
    """

    def __init__(self, api_key: str, base_url: str = "https://waba-sandbox.360dialog.io/v1") -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")

    def _headers(self) -> Dict[str, str]:
        return {
            "D360-API-KEY": self.api_key,
            "Content-Type": "application/json",
        }

    def send_text(self, to: str, body: str) -> requests.Response:
        """
        Send a text message using /messages endpoint.
        """
        url = f"{self.base_url}/messages"
        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": to,
            "type": "text",
            "text": {"body": body},
        }
        print(f"[d360] sending payload: {json.dumps(payload, indent=2)}")
        return requests.post(url, headers=self._headers(), json=payload, timeout=30)

    def set_webhook(self, webhook_url: str) -> requests.Response:
        """
        Register webhook URL using /configs/webhook endpoint.
        """
        url = f"{self.base_url}/configs/webhook"
        payload = {"url": webhook_url}
        return requests.post(url, headers=self._headers(), json=payload, timeout=30)
