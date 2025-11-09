# backend/models/llm.py
import requests
from typing import Optional
from config import DEEPSEEK_API_KEY, DEEPSEEK_API_BASE, DEEPSEEK_MODEL

class DeepSeekClient:
    """
    Thin wrapper for DeepSeek/OpenAI-like chat completions.
    Exposes `.key` so callers can detect absence of a key.
    """
    def __init__(self):
        self.base = DEEPSEEK_API_BASE.rstrip("/")
        self.key = DEEPSEEK_API_KEY
        self.model = DEEPSEEK_MODEL

    def chat(self, system: str, user: str, timeout: int = 90) -> str:
        if not self.key:
            raise RuntimeError("DeepSeek API key not configured.")
        url = f"{self.base}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user}
            ],
            "temperature": 0.2
        }
        r = requests.post(url, json=payload, headers=headers, timeout=timeout)
        if r.status_code != 200:
            # Log helpful info for debugging (printed to console)
            print(f"[DeepSeek] status: {r.status_code} body: {r.text}")
        r.raise_for_status()
        data = r.json()
        # defensive access
        return data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
