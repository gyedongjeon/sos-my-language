"""The text of a web page, for a topic made from a link."""

from urllib.parse import urlsplit

from .web import HTTPException

# A text shorter than this leaves too little to talk about; a longer one is cut to MAX_SOURCE.
MIN_SOURCE = 100
MAX_SOURCE = 30000
UNREADABLE = (
    "Could not read a text from this link (the page may need a login, be a video, or load its "
    "text with JavaScript). Paste the text instead."
)
NO_LINKS = "Links cannot be read on this device yet. Paste the text instead."
# Sites whose pages hold a video and no text of it: reading one gives menus and legal notes.
VIDEO_HOSTS = {"youtube.com", "youtu.be", "vimeo.com", "tiktok.com", "twitch.tv"}
VIDEO = "This link leads to a video, which cannot be read. Paste its transcript or a text about it instead."


def page_text(url: str) -> str:
    """The readable text of a web page, such as an article or the transcript of a speech."""
    host = (urlsplit(url).hostname or "").lower()
    if any(host == site or host.endswith(f".{site}") for site in VIDEO_HOSTS):
        raise HTTPException(status_code=422, detail=VIDEO)

    try:
        import trafilatura  # Imported here: it is slow to import and only needed for links.
    except ImportError as e:
        # On Android, for which what it needs is not built.
        raise HTTPException(status_code=422, detail=NO_LINKS) from e

    html = trafilatura.fetch_url(url)
    text = (trafilatura.extract(html) or "").strip() if html else ""
    if len(text) < MIN_SOURCE:
        raise HTTPException(status_code=422, detail=UNREADABLE)
    return text[:MAX_SOURCE]
