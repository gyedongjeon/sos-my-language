"""The other apps of the SOS series, from the list the site keeps for the apps."""

import base64
import json
import ssl
import urllib.request

import certifi
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, ValidationError

router = APIRouter(prefix="/api")

SITE = "https://sosmy.app/"
# What the site calls this app.
THIS_APP = "language"
_TIMEOUT = 5
_LIMIT = 1_000_000

# The lists loaded since the app was started, by language.
_loaded: dict[str, list["OtherApp"]] = {}


class OtherApp(BaseModel):
    slug: str
    name: str
    tagline: str
    summary: str
    url: str
    # In the list its address; for the page the image itself, so that only the backend asks the site.
    icon: str | None = None
    platforms: list[str] = []


def _get(address: str) -> bytes:
    # certifi's CA bundle: some Python installs ship without root certificates.
    tls = ssl.create_default_context(cafile=certifi.where())
    # The site refuses Python's own name; the app's says nothing about who uses it.
    request = urllib.request.Request(address, headers={"User-Agent": "SOS-My-Language"})
    with urllib.request.urlopen(request, timeout=_TIMEOUT, context=tls) as reply:
        return reply.read(_LIMIT)


def _icon(address: str | None) -> str | None:
    if not address or not address.startswith(SITE):
        return None
    try:
        return "data:image/svg+xml;base64," + base64.b64encode(_get(address)).decode()
    except OSError:
        return None


def _read(entry: object) -> OtherApp | None:
    """An app of the list; None for one that cannot be shown or that leads away from the site."""
    try:
        app = OtherApp.model_validate(entry)
    except ValidationError:
        return None
    if app.slug == THIS_APP or not app.url.startswith(SITE):
        return None
    return app.model_copy(update={"icon": _icon(app.icon)})


@router.get("/other-apps", response_model=list[OtherApp])
def other_apps(locale: str = Query(pattern=r"^[a-z]{2}(-[a-z]{2,8})?$")) -> list[OtherApp]:
    if locale not in _loaded:
        try:
            entries = json.loads(_get(f"{SITE}api/v1/apps/{locale}.json"))["apps"]
            if not isinstance(entries, list):
                raise ValueError("not a list")
        # A ValueError also covers text that is not JSON or not UTF-8.
        except (OSError, ValueError, KeyError, TypeError) as e:
            raise HTTPException(status_code=502, detail="The list of apps could not be loaded.") from e
        _loaded[locale] = [app for app in map(_read, entries) if app]
    return _loaded[locale]
