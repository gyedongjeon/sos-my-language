"""Asks LLM providers directly, with Python alone, where LiteLLM cannot run (Android)."""

import http.client
import json
import ssl
from time import sleep

import certifi

from .llm import SETUP_HINT, LLMError

# Where each provider takes requests in OpenAI's form; Anthropic has a form of its own.
CHAT = {
    "gemini": ("generativelanguage.googleapis.com", "/v1beta/openai/chat/completions"),
    "openai": ("api.openai.com", "/v1/chat/completions"),
    "openrouter": ("openrouter.ai", "/api/v1/chat/completions"),
}
PROVIDERS = (*CHAT, "anthropic")
# Anthropic requires a limit.
MAX_TOKENS = 4000
# More than any reply is long.
LIMIT = 5_000_000
# What not every model takes; the prompts ask for all that matters in words as well.
OPTIONAL = ("response_format", "reasoning_effort")


def post(host: str, path: str, headers: dict[str, str], body: str, timeout: float) -> tuple[int, str]:
    """The status and text of an answer. Redirects are not followed: the key is for this host only."""
    # certifi's CA bundle: Python has no root certificates of its own on Android.
    tls = ssl.create_default_context(cafile=certifi.where())
    connection = http.client.HTTPSConnection(host, timeout=timeout, context=tls)
    try:
        connection.request("POST", path, body.encode(), headers)
        response = connection.getresponse()
        return response.status, response.read(LIMIT).decode("utf-8", errors="replace")
    finally:
        connection.close()


def _request(provider: str, name: str, api_key: str, system: str, user: str, params: dict):
    """The host, path, headers, and body of a request."""
    headers = {"Content-Type": "application/json"}
    if provider == "anthropic":
        return "api.anthropic.com", "/v1/messages", {
            **headers, "x-api-key": api_key, "anthropic-version": "2023-06-01",
        }, {
            "model": name,
            "system": system,
            "messages": [{"role": "user", "content": user}],
            "max_tokens": params.get("max_tokens", MAX_TOKENS),
        }
    body = {
        "model": name,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        **{key: params[key] for key in OPTIONAL if key in params},
    }
    if "max_tokens" in params:
        body["max_completion_tokens" if provider == "openai" else "max_tokens"] = params["max_tokens"]
    return *CHAT[provider], {**headers, "Authorization": f"Bearer {api_key}"}, body


def _reply(provider: str, text: str) -> str:
    try:
        answer = json.loads(text)
        if provider == "anthropic":
            return "".join(part["text"] for part in answer["content"] if part["type"] == "text")
        return answer["choices"][0]["message"]["content"] or ""
    except (ValueError, KeyError, IndexError, TypeError) as e:
        raise LLMError("The provider answered in an unexpected form.") from e


def _reason(text: str) -> str:
    """What a provider says went wrong."""
    try:
        answer = json.loads(text)
        # Gemini wraps its errors in a list.
        return str((answer[0] if isinstance(answer, list) else answer)["error"]["message"])
    except (ValueError, KeyError, IndexError, TypeError):
        return ""


def send(
    model: str, api_key: str | None, system: str, user: str, *, timeout: float, num_retries: int, **params
) -> str:
    provider, _, name = model.partition("/")
    if provider not in PROVIDERS:
        raise LLMError(f"The provider {provider} cannot be used on this device. {SETUP_HINT}")
    rejected = f"The API key for {model} is missing or invalid. {SETUP_HINT}"
    if not api_key:
        raise LLMError(rejected)
    left = num_retries
    while True:
        host, path, headers, body = _request(provider, name, api_key, system, user, params)
        try:
            status, text = post(host, path, headers, json.dumps(body), timeout)
        # Before ValueError, which an untrusted certificate is as well.
        except (OSError, http.client.HTTPException):
            status, text = 0, ""
        except ValueError:
            # A key that cannot be put in a header. The cause, which may quote it, is left out.
            raise LLMError(rejected) from None
        if status == 200:
            return _reply(provider, text)
        if (status in (0, 429) or status >= 500) and left > 0:
            sleep(2 ** (num_retries - left))
            left -= 1
            continue
        reason = _reason(text).replace(api_key, "…")[:300]
        if status in (401, 403) or status == 400 and "api key" in reason.lower():
            raise LLMError(rejected)
        if status == 400 and any(key in body for key in OPTIONAL):
            params = {key: value for key, value in params.items() if key not in OPTIONAL}
            continue
        if status == 429:
            raise LLMError("The LLM provider's rate limit was reached. Try again shortly.")
        if status == 0:
            raise LLMError(f"Could not reach the LLM provider for {model}.")
        raise LLMError(f"The LLM provider rejected the request for {model}: {reason or f'HTTP {status}'}")
