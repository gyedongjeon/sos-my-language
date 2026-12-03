"""One entry point for calling any LLM provider."""

import os

from .db import get_connection
from .web import BaseModel, ValidationError

SETUP_HINT = "Choose a model and enter its API key on the Settings page."

class LLMError(Exception):
    """Raised with a user-facing message when the model cannot produce a reply."""


def _no_transport(*args, **params):
    raise LLMError("AI models cannot be called here.")


# How a request is sent to a provider; set by what the app runs on (`main.py`).
send = _no_transport
# The providers that can be asked, where not every one can (`bridge.py`); None for any.
providers: tuple[str, ...] | None = None


def llm_config() -> tuple[str, str | None]:
    """The model ("<provider>/<model>") and API key to use.

    The model saved on the Settings page comes first, with its saved key. Otherwise LLM_MODEL
    from the environment is used and LiteLLM reads that provider's key from the environment
    too (returned here as None).
    """
    with get_connection() as conn:
        rows = conn.execute("SELECT key, value FROM settings WHERE key IN ('llm_model', 'llm_api_key')")
        saved = {row["key"]: row["value"] for row in rows}
    if saved.get("llm_model"):
        return saved["llm_model"], saved.get("llm_api_key")
    return os.environ.get("LLM_MODEL", "").strip(), None


def complete(system: str, user: str | list[dict], **params) -> str:
    """Send one system + user message and return the model's text reply.

    `user` is plain text, or a list of content parts when sending audio. Extra keyword
    arguments (e.g. response_format, timeout) are passed through to the transport.
    """
    model, api_key = llm_config()
    if not model:
        raise LLMError(f"No model is configured. {SETUP_HINT}")
    # Providers return transient 429/503 under load; retry a couple of times. Fail fast instead
    # of leaving the conversation waiting on a stalled request.
    text = (send(model, api_key, system, user, **{"num_retries": 2, "timeout": 30, **params}) or "").strip()
    if not text:
        raise LLMError("The model returned an empty reply.")
    return text


def format_conversation(messages: list[tuple[str, str]]) -> str:
    """Render (speaker, text) messages as a transcript, one line per message."""
    return "\n".join(f"{speaker}: {text}" for speaker, text in messages)


def parse_json_reply[T: BaseModel](reply: str, model: type[T]) -> T:
    """Validate a model's JSON reply against a schema."""
    # Some providers wrap JSON in a Markdown code fence.
    reply = reply.strip().removeprefix("```json").removeprefix("```").removesuffix("```")
    try:
        return model.model_validate_json(reply)
    except ValidationError as e:
        raise LLMError(f"The model returned a reply in an unexpected format: {e}") from e
