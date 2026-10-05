import re
from urllib.parse import parse_qs, urlparse

_YOUTUBE_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")
_VIMEO_ID = re.compile(r"^\d+$")


def video_embed_url(url):
    """Transforme un lien YouTube ou Vimeo en URL intégrable. Renvoie None pour tout autre lien."""
    if not url:
        return None
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower().removeprefix("www.")
    if host in {"youtube.com", "m.youtube.com"} and parsed.path == "/watch":
        video_id = (parse_qs(parsed.query).get("v") or [""])[0]
    elif host == "youtu.be":
        video_id = parsed.path.lstrip("/")
    elif host == "youtube.com" and parsed.path.startswith("/embed/"):
        video_id = parsed.path.split("/")[2]
    elif host == "vimeo.com":
        vimeo_id = parsed.path.lstrip("/").split("/")[0]
        return f"https://player.vimeo.com/video/{vimeo_id}" if _VIMEO_ID.match(vimeo_id) else None
    else:
        return None
    return f"https://www.youtube-nocookie.com/embed/{video_id}" if _YOUTUBE_ID.match(video_id) else None
