"""What the Android app calls the backend through, without FastAPI and Pydantic. That it answers
as HTTP does is checked by running the tests of the requests over it as well (see conftest.py)."""

import json
import os
import subprocess
import sys
from pathlib import Path

BACKEND = Path(__file__).parent.parent
PLAIN = {**os.environ, "SOS_MY_LANGUAGE_PLAIN": "1"}
# What only the desktop has: pages and speech over HTTP, and LiteLLM.
DESKTOP_ONLY = {
    "test_app", "test_bridge", "test_downloads", "test_isolation", "test_live_llm", "test_plain", "test_python_version",
    "test_speech", "test_startup", "test_transcribe", "test_voice_choice",
}  # fmt: skip


def run(code):
    """Runs Python code in a fresh interpreter, with none of what is not built for Android."""
    missing = (
        "import sys\n"
        "for name in ('fastapi', 'pydantic', 'pydantic_core', 'litellm', 'starlette', 'trafilatura', 'lxml', 'numpy',"
        " 'faster_whisper', 'kokoro_onnx', 'piper', 'supertonic'):\n"
        "    sys.modules[name] = None\n"
        "import json\n"
        "from app import bridge, db\n"
        "db.init_db()\n"
        "def ask(method, address, body=None):\n"
        "    answer = bridge.handle(method, address, body if body is None or isinstance(body, str) else json.dumps(body))\n"
        "    return [answer.status, json.loads(answer.body) if answer.body else None]\n"
    )
    done = subprocess.run([sys.executable, "-c", missing + code], cwd=BACKEND, capture_output=True, text=True, env=PLAIN)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def test_the_bridge_needs_only_what_android_has():
    assert run("print(json.dumps(ask('GET', '/api/health')))") == [200, {"status": "ok"}]


def test_the_requests_are_answered_as_over_http():
    files = [str(file) for file in sorted((BACKEND / "tests").glob("test_*.py")) if file.stem not in DESKTOP_ONLY]
    done = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *files],
        cwd=BACKEND, capture_output=True, text=True, env=PLAIN,
    )  # fmt: skip
    assert done.returncode == 0, done.stdout[-5000:]


def test_an_address_the_app_does_not_have_is_not_found():
    asked = "print(json.dumps([ask('GET', '/api/nothing')[0], ask('DELETE', '/api/topics')[0], ask('GET', '/api/voices')[0]]))"
    assert run(asked) == [404, 404, 404]


def test_the_videos_are_there():
    assert run("print(json.dumps(ask('GET', '/api/videos')))") == [200, []]


def test_the_app_starts_before_what_reads_and_searches_youtube_is_loaded():
    loaded = "print(json.dumps([name for name in ('youtube_transcript_api', 'yt_dlp', 'requests') if name in sys.modules]))"
    assert run(loaded) == []


def test_a_request_that_cannot_be_read_is_refused():
    bodies = "[None, '', '{', '[]', 'null', {}, {'topic_id': 'x'}]"
    assert run(f"print(json.dumps([ask('POST', '/api/conversations', body)[0] for body in {bodies}]))") == [422] * 7
    assert run("print(json.dumps(ask('GET', '/api/conversations/x')[0]))") == 422
    assert run("print(json.dumps([ask('GET', '/api/other-apps')[0], ask('GET', '/api/other-apps?locale=../x')[0]]))") == [422, 422]


def test_an_unexpected_failure_is_answered_without_its_cause():
    code = (
        "from app import topics\n"
        "def broken(): raise RuntimeError('a path on the phone')\n"
        "topics.current_language = broken\n"
        "print(json.dumps(ask('GET', '/api/topics')))"
    )
    assert run(code) == [500, {"detail": "Internal Server Error"}]


def test_a_provider_that_cannot_be_asked_is_refused():
    code = "print(json.dumps(ask('PUT', '/api/settings/llm', {'model': 'mistral/small', 'api_key': 'k'})))"
    status, body = run(code)
    assert status == 422 and "mistral" in body["detail"]


def test_a_link_asks_for_the_text_instead():
    code = "print(json.dumps(ask('POST', '/api/topics/from-text', {'url': 'https://example.org/news'})))"
    status, body = run(code)
    assert status == 422 and "Paste the text" in body["detail"]
