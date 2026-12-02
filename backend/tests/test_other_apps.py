"""The other apps of the series, listed by the site."""

import io
import json
import urllib.error

import pytest

from app import other_apps

SITE = "https://sosmy.app"
SVG = b"<svg xmlns='http://www.w3.org/2000/svg'/>"


def listed(slug, **changes):
    return {
        "slug": slug,
        "name": f"SOS My {slug.title()}",
        "tagline": "A tagline",
        "summary": "A summary.",
        "url": f"{SITE}/ko/{slug}/",
        "icon": f"{SITE}/icons/{slug}.svg",
        "platforms": ["macOS"],
        **changes,
    }


@pytest.fixture
def site(monkeypatch):
    """The site by address; what is missing from it cannot be reached."""
    pages, asked, agents = {}, [], set()

    def urlopen(request, **kwargs):
        address = request.full_url
        agents.add(request.get_header("User-agent"))
        asked.append(address)
        if address not in pages:
            raise urllib.error.URLError("unreachable")
        return io.BytesIO(pages[address])

    def serve(*apps, locale="ko", icons=True):
        pages[f"{SITE}/api/v1/apps/{locale}.json"] = json.dumps({"apps": apps}).encode()
        if icons:
            pages.update({app["icon"]: SVG for app in apps if isinstance(app, dict) and "icon" in app})

    monkeypatch.setattr(other_apps.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(other_apps, "_loaded", {})
    serve.asked = asked
    serve.pages = pages
    serve.agents = agents
    return serve


def test_other_apps_are_listed_without_this_one(client, site):
    site(listed("interview"), listed("language"), listed("feed"))
    reply = client.get("/api/other-apps", params={"locale": "ko"})
    assert reply.status_code == 200
    assert [app["slug"] for app in reply.json()] == ["interview", "feed"]


def test_icon_comes_with_the_list(client, site):
    site(listed("feed"))
    app = client.get("/api/other-apps", params={"locale": "ko"}).json()[0]
    assert app["icon"].startswith("data:image/svg+xml;base64,")
    assert app["name"] == "SOS My Feed"


def test_app_is_listed_without_an_icon_that_cannot_be_loaded(client, site):
    site(listed("feed"), icons=False)
    assert client.get("/api/other-apps", params={"locale": "ko"}).json()[0]["icon"] is None


def test_list_is_loaded_once_for_each_language(client, site):
    site(listed("feed"))
    site(listed("feed"), locale="en")
    for locale in ("ko", "ko", "en"):
        client.get("/api/other-apps", params={"locale": locale})
    assert [address for address in site.asked if address.endswith(".json")] == [
        f"{SITE}/api/v1/apps/ko.json",
        f"{SITE}/api/v1/apps/en.json",
    ]


def test_unreachable_site_is_reported_and_asked_again(client, site):
    assert client.get("/api/other-apps", params={"locale": "ko"}).status_code == 502
    site(listed("feed"))
    assert client.get("/api/other-apps", params={"locale": "ko"}).status_code == 200


@pytest.mark.parametrize("page", [b"<html>", b"[]", b"{}", b'{"apps": 1}', b"\xff"])
def test_reply_that_is_not_a_list_is_reported(client, site, page):
    site.pages[f"{SITE}/api/v1/apps/ko.json"] = page
    assert client.get("/api/other-apps", params={"locale": "ko"}).status_code == 502


def test_app_that_cannot_be_read_is_left_out(client, site):
    broken = listed("broken")
    del broken["name"]
    site(broken, "text", listed("feed", later_field=1))
    assert [app["slug"] for app in client.get("/api/other-apps", params={"locale": "ko"}).json()] == ["feed"]


@pytest.mark.parametrize("url", ["http://sosmy.app/feed/", "https://sosmy.app.example/", "javascript:alert(1)"])
def test_app_that_leads_away_from_the_site_is_left_out(client, site, url):
    site(listed("feed", url=url))
    assert client.get("/api/other-apps", params={"locale": "ko"}).json() == []


def test_icon_from_elsewhere_is_not_loaded(client, site):
    site(listed("feed", icon="file:///etc/passwd"))
    assert client.get("/api/other-apps", params={"locale": "ko"}).json()[0]["icon"] is None
    assert "file:///etc/passwd" not in site.asked


@pytest.mark.parametrize("locale", ["", "../x", "ko.json", "KO", "ko/../en"])
def test_language_that_is_no_code_is_refused(client, site, locale):
    assert client.get("/api/other-apps", params={"locale": locale}).status_code == 422
    assert site.asked == []


def test_site_is_asked_in_the_name_of_the_app(client, site):
    # The site refuses Python's own name.
    site(listed("feed"))
    client.get("/api/other-apps", params={"locale": "ko"})
    assert site.agents == {"SOS-My-Language"}
