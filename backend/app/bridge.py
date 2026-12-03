"""Answers the pages' requests without a web server, for the Android app.

The Android app opens no port, which any other app of the phone could reach: its pages hand their
requests to the app, which calls `handle`. The routes are those of the desktop, on `plain.py`.
What needs packages that are not built for Android is left out: the app hears and speaks with
Android itself.
"""

import json
import logging
import os
from typing import NamedTuple
from urllib.parse import parse_qs, unquote, urlsplit

# Before the routes are imported (`web.py`).
os.environ["SOS_MY_LANGUAGE_PLAIN"] = "1"

from . import (  # noqa: E402
    corrections,
    history,
    llm,
    other_apps,
    patterns,
    providers,
    settings,
    similar_videos,
    topics,
    translations,
    videos,
    word_lookup,
)
from .plain import APIRouter, HTTPException, ValidationError  # noqa: E402

JSON = {"Content-Type": "application/json"}
# LiteLLM cannot run on Android; these are asked directly.
llm.send, llm.providers = providers.send, providers.PROVIDERS

own = APIRouter(prefix="/api")


@own.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


ROUTES = [
    route
    for router in (
        own,
        corrections.router,
        history.router,
        other_apps.router,
        patterns.router,
        settings.router,
        similar_videos.router,
        topics.router,
        translations.router,
        videos.router,
        word_lookup.router,
    )
    for route in router.routes
]


class Answer(NamedTuple):
    status: int
    body: bytes
    headers: dict[str, str]


def _answer(status: int, value) -> Answer:
    return Answer(status, b"" if status == 204 else json.dumps(value).encode(), JSON)


def handle(method: str, address: str, body: str | None = None) -> Answer:
    """Answers a request to an address such as `/api/topics`; a failure is an answer too."""
    try:
        parts = urlsplit(address)
        query = {key: values[-1] for key, values in parse_qs(parts.query, keep_blank_values=True).items()}
        for route in ROUTES:
            found = route.pattern.fullmatch(unquote(parts.path))
            if found and route.method == method:
                return _answer(*route.call(found.groupdict(), query, body or ""))
        raise HTTPException(status_code=404, detail="Not found")
    except HTTPException as problem:
        return _answer(problem.status_code, {"detail": problem.detail})
    except ValidationError as e:
        # A list, as FastAPI's: the page shows its own words for it.
        return _answer(422, {"detail": [{"msg": str(e)}]})
    except Exception:
        # The boundary with the app, as the web server is on the desktop.
        logging.getLogger(__name__).exception("The request failed")
        return _answer(500, {"detail": "Internal Server Error"})
