"""The providers asked without LiteLLM, as on Android."""

import json
import ssl

import pytest

from app import llm, providers

KEY = "secret-key-1234"


def chat(text):
    return 200, json.dumps({"choices": [{"message": {"content": text}}]})


@pytest.fixture
def web(monkeypatch):
    """Answers requests in the order given to it, and keeps what was sent."""

    class Web:
        def __init__(self):
            self.answers, self.sent, self.waits = [], [], []

    web = Web()

    def post(host, path, headers, body, timeout):
        web.sent.append({"host": host, "path": path, "headers": headers, "body": json.loads(body), "timeout": timeout})
        answer = web.answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer

    monkeypatch.setattr(providers, "post", post)
    monkeypatch.setattr(providers, "sleep", web.waits.append)
    return web


def ask(model="openai/gpt-4o-mini", key=KEY, **params):
    return providers.send(model, key, "Be brief.", "Hello", **{"timeout": 30, "num_retries": 2, **params})


@pytest.mark.parametrize(
    "model, host, path, name",
    [
        ("openai/gpt-4o-mini", "api.openai.com", "/v1/chat/completions", "gpt-4o-mini"),
        ("openrouter/google/gemini-2.5-flash-lite", "openrouter.ai", "/api/v1/chat/completions", "google/gemini-2.5-flash-lite"),
        ("gemini/gemini-3.1-flash-lite", "generativelanguage.googleapis.com", "/v1beta/openai/chat/completions", "gemini-3.1-flash-lite"),
    ],
)
def test_a_provider_is_sent_the_request_with_its_key(web, model, host, path, name):
    web.answers = [chat("Hi")]
    assert ask(model) == "Hi"
    sent = web.sent[0]
    assert (sent["host"], sent["path"], sent["body"]["model"]) == (host, path, name)
    assert sent["headers"]["Authorization"] == f"Bearer {KEY}"
    assert [m["content"] for m in sent["body"]["messages"]] == ["Be brief.", "Hello"]


def test_anthropic_is_asked_in_its_own_form(web):
    web.answers = [(200, json.dumps({"content": [{"type": "thinking", "thinking": "Hm"}, {"type": "text", "text": "Hi"}]}))]
    assert ask("anthropic/claude-haiku-5-5", response_format={"type": "json_object"}, reasoning_effort="low") == "Hi"
    sent = web.sent[0]
    assert (sent["host"], sent["path"]) == ("api.anthropic.com", "/v1/messages")
    assert sent["headers"]["x-api-key"] == KEY and sent["headers"]["anthropic-version"]
    assert sent["body"]["system"] == "Be brief." and sent["body"]["max_tokens"] > 0
    assert "response_format" not in sent["body"] and "reasoning_effort" not in sent["body"]


def test_openai_is_told_the_limit_by_its_present_name(web):
    web.answers = [chat("Hi"), chat("Hi")]
    ask("openai/gpt-4o-mini", max_tokens=1000)
    ask("openrouter/a/b", max_tokens=1000)
    assert web.sent[0]["body"]["max_completion_tokens"] == 1000 and "max_tokens" not in web.sent[0]["body"]
    assert web.sent[1]["body"]["max_tokens"] == 1000


def test_what_a_model_does_not_support_is_left_out(web):
    web.answers = [(400, '{"error": {"message": "Unsupported parameter: reasoning_effort"}}'), chat("{}")]
    assert ask(response_format={"type": "json_object"}, reasoning_effort="low") == "{}"
    assert web.sent[0]["body"]["reasoning_effort"] == "low"
    assert "reasoning_effort" not in web.sent[1]["body"] and "response_format" not in web.sent[1]["body"]


def test_a_request_refused_for_good_is_reported_with_the_reason(web):
    web.answers = [(404, '{"error": {"message": "No such model"}}')]
    with pytest.raises(llm.LLMError, match="No such model"):
        ask()


def test_a_rejected_key_is_reported(web):
    for answer in [(401, "{}"), (403, "{}"), (400, '[{"error": {"message": "API key not valid. Pass a valid API key."}}]')]:
        web.answers = [answer]
        with pytest.raises(llm.LLMError, match="API key .* missing or invalid"):
            ask("gemini/gemini-3.1-flash-lite")


def test_the_key_is_never_part_of_an_error(web):
    for answer in [(404, json.dumps({"error": {"message": f"Bad {KEY}"}})), OSError(f"Failed {KEY}"), ValueError(f"Bad header {KEY}")]:
        web.answers = [answer] * 3
        with pytest.raises(llm.LLMError) as caught:
            ask()
        assert KEY not in str(caught.value)


def test_a_busy_provider_is_asked_again(web):
    web.answers = [(503, "busy"), OSError("timed out"), chat("Hi")]
    assert ask() == "Hi"
    assert len(web.waits) == 2


def test_a_provider_that_stays_busy_is_reported(web):
    web.answers = [(429, "{}")]
    with pytest.raises(llm.LLMError, match="rate limit"):
        ask(num_retries=0)


def test_an_untrusted_connection_is_not_taken_for_a_rejected_key(web):
    web.answers = [ssl.SSLCertVerificationError("self-signed")]
    with pytest.raises(llm.LLMError, match="Could not reach"):
        ask(num_retries=0)


def test_an_unreadable_answer_is_reported(web):
    for body in ("<html>", "[]", "{}", '{"choices": []}', '{"choices": [{"message": null}]}'):
        web.answers = [(200, body)]
        with pytest.raises(llm.LLMError, match="unexpected"):
            ask()


def test_a_reply_without_text_is_empty(web):
    web.answers = [(200, '{"choices": [{"message": {"content": null}}]}')]
    assert ask() == ""


def test_a_key_is_needed(web):
    with pytest.raises(llm.LLMError, match="API key"):
        ask(key=None)
    assert web.sent == []
