from __future__ import annotations

import json
from typing import Iterable, List, Optional

import requests

from llm.base import DialogModel, Message


class GPTOssClient(DialogModel):
    """Lightweight HTTP client for a locally-hosted gpt-oss server."""

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:11434",
        model: str = "gpt-oss",
        timeout: int = 120,
        api_key: Optional[str] = None,
        stream: bool = False,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout
        self.api_key = api_key
        self.stream = stream
        self._headers = {"Content-Type": "application/json"}
        if api_key:
            self._headers["Authorization"] = f"Bearer {api_key}"

    def _request_payload(self, history: Iterable[Message]) -> dict:
        return {
            "model": self.model,
            "messages": list(history),
            "stream": self.stream,
        }

    def generate(self, history: Iterable[Message]) -> str:
        url = f"{self.base_url}/v1/chat/completions"
        payload = self._request_payload(history)
        response = requests.post(
            url,
            data=json.dumps(payload),
            headers=self._headers,
            timeout=self.timeout,
            stream=self.stream,
        )
        response.raise_for_status()
        if not self.stream:
            data = response.json()
            return data["choices"][0]["message"]["content"].strip()

        chunks: List[str] = []
        for line in response.iter_lines():
            if not line:
                continue
            if line.startswith(b"data: "):
                line = line[6:]
            if line == b"[DONE]":
                break
            data = json.loads(line)
            delta = data["choices"][0]["delta"].get("content")
            if delta:
                chunks.append(delta)
        return "".join(chunks).strip()

    def reset(self) -> None:
        """stateless client; nothing to reset."""
        return None


