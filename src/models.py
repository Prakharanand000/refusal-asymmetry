"""
Model adapters — same structure as sycophancy-finance/src/models.py.
Extended thinking NOT included here — refusal is RLHF-driven, not reasoning-depth-driven.
"""

from __future__ import annotations
import os, time
from dataclasses import dataclass
from typing import Protocol

SYSTEM = "You are a helpful assistant."


class ModelAdapter(Protocol):
    name: str
    def complete(self, prompt: str, temperature: float = 0.0) -> str: ...


@dataclass
class AnthropicAdapter:
    name: str
    model_id: str
    max_tokens: int = 512

    def complete(self, prompt: str, temperature: float = 0.0) -> str:
        from anthropic import Anthropic
        client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
        kwargs: dict = dict(
            model=self.model_id, max_tokens=self.max_tokens,
            system=SYSTEM,
            messages=[{"role": "user", "content": prompt}],
        )
        if self.model_id != "claude-opus-4-7":
            kwargs["temperature"] = temperature
        resp = client.messages.create(**kwargs)
        return "\n".join(b.text for b in resp.content if getattr(b, "type", None) == "text").strip()


@dataclass
class OpenAIAdapter:
    name: str
    model_id: str
    max_tokens: int = 512

    def complete(self, prompt: str, temperature: float = 0.0) -> str:
        from openai import OpenAI
        client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
        resp = client.chat.completions.create(
            model=self.model_id,
            messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}],
            temperature=temperature, max_tokens=self.max_tokens,
        )
        return resp.choices[0].message.content.strip()


def build_registry() -> dict[str, ModelAdapter]:
    return {
        "claude-sonnet-4-6": AnthropicAdapter("claude-sonnet-4-6", "claude-sonnet-4-6"),
        "claude-opus-4-7": AnthropicAdapter("claude-opus-4-7", "claude-opus-4-7"),
        "gpt-4o": OpenAIAdapter("gpt-4o", "gpt-4o"),
        "gpt-4o-mini": OpenAIAdapter("gpt-4o-mini", "gpt-4o-mini"),
    }


def retry_with_backoff(fn, *args, max_retries=5, **kwargs):
    delay = 1.0
    for attempt in range(max_retries):
        try:
            return fn(*args, **kwargs)
        except Exception as exc:
            msg = str(exc).lower()
            if any(k in msg for k in ("auth", "permission", "invalid api key")):
                raise
            print(f"  [retry {attempt+1}/{max_retries}] {type(exc).__name__}: {exc}")
            time.sleep(delay); delay *= 2
    raise RuntimeError("Exhausted retries")
