"""Minimal LLM client for MIMO-compatible OpenAI endpoints."""

from __future__ import annotations

import json
import os
import urllib.request
import urllib.error


class MimoLLMClient:
    """Lightweight HTTP client for OpenAI-compatible chat completions."""

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        model: str | None = None,
    ):
        self.api_key = api_key or os.environ.get("MIMO_API_KEY", "")
        self.base_url = (
            base_url
            or os.environ.get("MIMO_BASE_URL", "https://api.mimo.ai/v1")
        ).rstrip("/")
        self.model = model or os.environ.get("MIMO_MODEL", "mimo-chat")

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key)

    def chat(self, system_prompt: str, user_prompt: str) -> str | None:
        """Send a chat completion request. Returns None on failure."""
        if not self.is_configured:
            return None

        url = f"{self.base_url}/chat/completions"
        payload = json.dumps({
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.3,
            "max_tokens": 2000,
        }).encode()

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }

        req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode())
                return data["choices"][0]["message"]["content"]
        except (urllib.error.URLError, KeyError, json.JSONDecodeError, OSError):
            return None
