"""Vidéo hébergée : fichiers sur le serveur (protégés) et Mux (lecture adaptative, liens signés)."""
from django.utils.translation import gettext
import base64
import hashlib
import hmac
import time

import requests
from django.conf import settings
from django.core import signing
from django.core.exceptions import ValidationError
from django.http import FileResponse, HttpResponse, StreamingHttpResponse

VIDEO_TYPES = {".mp4": "video/mp4", ".webm": "video/webm", ".mov": "video/mp4"}
STREAM_TOKEN_SECONDS = 6 * 3600
MUX_API = "https://api.mux.com"
TIMEOUT = 15


# ---------------------------------------------------------------- validation des téléversements

def validate_video(upload):
    name = upload.name.lower()
    ext = "." + name.rsplit(".", 1)[-1] if "." in name else ""
    if ext not in VIDEO_TYPES:
        raise ValidationError(gettext("Formats acceptés : MP4, WebM ou MOV."))
    if upload.size > settings.VIDEO_MAX_MB * 1024 * 1024:
        raise ValidationError(gettext("La vidéo dépasse %(video_max_mb)s Mo. Pour de gros fichiers, utilisez Mux.") % {"video_max_mb": settings.VIDEO_MAX_MB})
    head = upload.read(16)
    upload.seek(0)
    is_mp4 = head[4:8] == b"ftyp"
    is_webm = head[:4] == b"\x1a\x45\xdf\xa3"
    if not ((ext == ".webm" and is_webm) or (ext in (".mp4", ".mov") and is_mp4)):
        raise ValidationError(gettext("Ce fichier n'est pas une vidéo valide."))
    return upload


def validate_captions(upload):
    if not upload.name.lower().endswith(".vtt"):
        raise ValidationError(gettext("Les sous-titres doivent être un fichier .vtt (WebVTT)."))
    if upload.size > 1024 * 1024:
        raise ValidationError(gettext("Le fichier de sous-titres dépasse 1 Mo."))
    head = upload.read(16)
    upload.seek(0)
    if not head.lstrip(b"\xef\xbb\xbf").startswith(b"WEBVTT"):
        raise ValidationError(gettext("Ce fichier n'est pas un fichier WebVTT (il doit commencer par WEBVTT)."))
    return upload


# ---------------------------------------------------------------- jeton de lecture (application mobile)

def stream_token(user, lesson):
    return signing.dumps({"u": user.pk, "l": lesson.pk}, salt="lesson-stream")


def token_allows(token, lesson):
    try:
        data = signing.loads(token, salt="lesson-stream", max_age=STREAM_TOKEN_SECONDS)
    except signing.BadSignature:
        return None
    return data["u"] if data.get("l") == lesson.pk else None


# ---------------------------------------------------------------- lecture avec Range (avance rapide)

def ranged_response(request, fieldfile, content_type):
    size = fieldfile.size
    header = request.headers.get("Range", "")
    if header.startswith("bytes=") and "," not in header:
        start_s, _, end_s = header[6:].partition("-")
        try:
            if start_s == "":
                start, end = max(0, size - int(end_s)), size - 1
            else:
                start, end = int(start_s), int(end_s) if end_s else size - 1
        except ValueError:
            return HttpResponse(status=416)
        end = min(end, size - 1)
        if start > end or start >= size:
            resp = HttpResponse(status=416)
            resp["Content-Range"] = f"bytes */{size}"
            return resp
        length = end - start + 1
        fh = fieldfile.open("rb")
        fh.seek(start)

        def chunks(chunk=64 * 1024):
            left = length
            while left > 0:
                data = fh.read(min(chunk, left))
                if not data:
                    break
                left -= len(data)
                yield data
            fh.close()

        resp = StreamingHttpResponse(chunks(), status=206, content_type=content_type)
        resp["Content-Range"] = f"bytes {start}-{end}/{size}"
        resp["Content-Length"] = str(length)
    else:
        resp = FileResponse(fieldfile.open("rb"), content_type=content_type)
        resp["Content-Length"] = str(size)
    resp["Accept-Ranges"] = "bytes"
    resp["Cache-Control"] = "private, max-age=3600"
    return resp


# ---------------------------------------------------------------- Mux

def mux_enabled():
    return bool(settings.MUX_TOKEN_ID and settings.MUX_TOKEN_SECRET and settings.MUX_SIGNING_KEY_ID
                and settings.MUX_SIGNING_PRIVATE_KEY and settings.MUX_WEBHOOK_SECRET)


# langues pour lesquelles Mux sait générer des sous-titres automatiques
MUX_CAPTION_LANGS = {"en", "es", "it", "pt", "de", "fr", "pl", "ru", "nl", "ca", "tr", "sv", "uk", "no", "fi", "sk", "el",
                     "cs", "hr", "da", "ro", "bg"}


def create_mux_upload(lesson, auto_captions=False):
    """Crée une adresse de téléversement direct (le navigateur envoie le fichier à Mux, pas à votre serveur).

    `auto_captions` : Mux génère les sous-titres dans la langue de la leçon.
    """
    settings_payload = {"playback_policy": ["signed"], "passthrough": str(lesson.pk)}
    if auto_captions:
        code = (lesson.captions_lang or "fr")[:2]
        settings_payload["input"] = [{"generated_subtitles": [{"language_code": code, "name": code.upper() + " (auto)"}]}]
    resp = requests.post(
        f"{MUX_API}/video/v1/uploads", timeout=TIMEOUT, auth=(settings.MUX_TOKEN_ID, settings.MUX_TOKEN_SECRET),
        json={"cors_origin": settings.SITE_URL, "new_asset_settings": settings_payload},
    )
    resp.raise_for_status()
    return resp.json()["data"]["url"]


def signed_playback_token(playback_id, seconds=6 * 3600):
    """Jeton JWT (RS256) exigé par Mux pour lire une vidéo à politique « signée »."""
    import jwt

    key = base64.b64decode(settings.MUX_SIGNING_PRIVATE_KEY)
    claims = {"sub": playback_id, "aud": "v", "exp": int(time.time()) + seconds, "kid": settings.MUX_SIGNING_KEY_ID}
    return jwt.encode(claims, key, algorithm="RS256", headers={"kid": settings.MUX_SIGNING_KEY_ID})


def verify_mux_signature(payload, header, tolerance=300):
    """En-tête `Mux-Signature: t=…,v1=…` : HMAC-SHA256 de « t.payload »."""
    try:
        parts = dict(p.split("=", 1) for p in header.split(","))
        timestamp, signature = parts["t"], parts["v1"]
    except (ValueError, KeyError):
        return False
    if abs(time.time() - int(timestamp)) > tolerance:
        return False
    expected = hmac.new(settings.MUX_WEBHOOK_SECRET.encode(), f"{timestamp}.".encode() + payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)


def apply_mux_event(event):
    """Met à jour la leçon selon l'événement Mux. Retourne True si traité."""
    from .models import Lesson

    data = event.get("data") or {}
    lesson = Lesson.objects.filter(pk=data.get("passthrough") or 0).first()
    if lesson is None:
        return False
    kind = event.get("type")
    if kind == "video.asset.ready":
        ids = data.get("playback_ids") or []
        lesson.mux_asset_id, lesson.mux_status = data.get("id", ""), "ready"
        lesson.mux_playback_id = ids[0]["id"] if ids else ""
    elif kind == "video.asset.errored":
        lesson.mux_status = "errored"
    elif kind == "video.asset.created":
        lesson.mux_asset_id, lesson.mux_status = data.get("id", ""), "processing"
    else:
        return False
    lesson.save(update_fields=["mux_asset_id", "mux_playback_id", "mux_status"])
    return True


def video_info(lesson, user=None):
    """Ce que le lecteur doit afficher : {'type': 'mux'|'file'|'url'|None, ...}."""
    if lesson.mux_status == "ready" and lesson.mux_playback_id and mux_enabled():
        return {"type": "mux", "playback_id": lesson.mux_playback_id, "token": signed_playback_token(lesson.mux_playback_id)}
    if lesson.video_file:
        return {"type": "file"}
    if lesson.video_url:
        return {"type": "url", "url": lesson.video_url}
    return {"type": None}

