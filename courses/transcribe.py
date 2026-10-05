"""Sous-titres automatiques des vidéos téléversées (service compatible avec l'API OpenAI) et transcription."""
import logging
import os
import re
import shutil
import subprocess
import tempfile
import threading

import requests
from django.conf import settings
from django.core.files.base import ContentFile
from django.utils.translation import gettext

log = logging.getLogger(__name__)
API_LIMIT = 24 * 1024 * 1024        # limite d'envoi du service (25 Mo) avec une marge
TIMEOUT = 900
MAX_VTT = 1024 * 1024
LANG_RE = re.compile(r"^[a-z]{2}$")

_TAG = re.compile(r"<[^>]+>")
_TIME = re.compile(r"^\s*(\d+:)?\d{2}:\d{2}[.,]\d{3}\s+-->\s+")


def enabled():
    return bool(settings.TRANSCRIBE_API_KEY)


def vtt_to_text(vtt):
    """WebVTT -> texte continu : sans en-tête, identifiants, minutage, balises ni répétitions consécutives."""
    lines, last = [], ""
    block = []
    for raw in vtt.replace("\r\n", "\n").split("\n") + [""]:
        line = raw.strip()
        if line == "":
            text = " ".join(block).strip()
            if text and text != last:
                lines.append(text)
                last = text
            block = []
            continue
        if line.startswith(("WEBVTT", "NOTE", "STYLE", "REGION")) or _TIME.match(line):
            if line.startswith(("WEBVTT", "NOTE", "STYLE", "REGION")):
                block = []
            continue
        if block == [] and line.isdigit():
            continue
        block.append(_TAG.sub("", line))
    # les premiers blocs peuvent contenir l'en-tête : déjà filtré ci-dessus
    return "\n".join(lines).strip()


def _extract_audio(video_path, tmp):
    """Piste audio mono 32 kb/s (≈ 14 Mo par heure) pour tenir sous la limite d'envoi."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return None
    out = os.path.join(tmp, "audio.mp3")
    subprocess.run([ffmpeg, "-y", "-i", video_path, "-vn", "-ac", "1", "-ar", "16000", "-b:a", "32k", out],
                   check=True, capture_output=True, timeout=1800)
    return out


def _request_vtt(path, language):
    url = settings.TRANSCRIBE_API_URL.rstrip("/") + "/audio/transcriptions"
    with open(path, "rb") as fh:
        resp = requests.post(
            url, timeout=TIMEOUT, headers={"Authorization": f"Bearer {settings.TRANSCRIBE_API_KEY}"},
            files={"file": (os.path.basename(path), fh)},
            data={"model": settings.TRANSCRIBE_MODEL, "response_format": "vtt", "language": language},
        )
    resp.raise_for_status()
    return resp.text


def run(lesson_pk):
    """Transcrit la vidéo d'une leçon et enregistre le fichier de sous-titres. Ne lève jamais."""
    from .models import Lesson

    lesson = Lesson.objects.filter(pk=lesson_pk).first()
    if lesson is None:
        return False
    language = lesson.captions_lang if LANG_RE.match(lesson.captions_lang or "") else "fr"
    try:
        with tempfile.TemporaryDirectory() as tmp:
            source = lesson.video_file.path
            try:
                audio = _extract_audio(source, tmp)
            except (subprocess.SubprocessError, OSError):
                audio = None
            path = audio or source
            if os.path.getsize(path) > API_LIMIT:
                raise ValueError("fichier trop gros pour le service (ffmpeg absent ou vidéo trop longue)")
            vtt = _request_vtt(path, language)
        if not vtt.lstrip("﻿").startswith("WEBVTT") or len(vtt.encode()) > MAX_VTT:
            raise ValueError("réponse inattendue du service de transcription")
        if lesson.captions_file:
            lesson.captions_file.delete(save=False)
        lesson.captions_file.save(f"auto-{lesson.pk}.vtt", ContentFile(vtt.encode("utf-8")), save=False)
        lesson.captions_lang = language
        lesson.transcript_status = "ready"
    except Exception:  # noqa: BLE001 - tout échec est affiché au professeur, jamais propagé
        log.exception("Transcription impossible pour la leçon %s", lesson_pk)
        lesson.transcript_status = "failed"
    lesson.save(update_fields=["captions_file", "captions_lang", "transcript_status"])
    return lesson.transcript_status == "ready"


def start(lesson):
    """Lance la transcription en arrière-plan (sur place pendant les tests)."""
    from .models import Lesson

    if not enabled():
        raise RuntimeError(gettext("La transcription automatique n'est pas configurée."))
    Lesson.objects.filter(pk=lesson.pk).update(transcript_status="processing")
    lesson.transcript_status = "processing"
    if settings.TRANSCRIBE_SYNC:
        run(lesson.pk)
    else:
        threading.Thread(target=run, args=(lesson.pk,), daemon=True).start()
