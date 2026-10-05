"""Export iCalendar (.ics) des séances, et liens « ajouter à Google Agenda / Outlook »."""
from datetime import timezone as dt_timezone
from urllib.parse import quote, urlencode

from django.conf import settings
from django.core import signing
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext

SALT = "live-ics-feed"


def _esc(text):
    return (str(text).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,")
            .replace("\r\n", "\\n").replace("\n", "\\n").replace("\r", "\\n"))


def _fold(line):
    """Lignes de 75 octets au plus (RFC 5545), sans couper un caractère."""
    raw = line.encode("utf8")
    if len(raw) <= 75:
        return line
    parts, current = [], b""
    limit = 75
    for ch in line:
        b = ch.encode("utf8")
        if len(current) + len(b) > limit:
            parts.append(current)
            current, limit = b"", 74
        current += b
    parts.append(current)
    return "\r\n ".join(p.decode("utf8") for p in parts)


def _utc(dt):
    return dt.astimezone(dt_timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def room_page_url(session):
    return settings.SITE_URL.rstrip("/") + reverse("live:room", args=[session.pk])


def _description(session):
    parts = [f"{session.course.title} · {session.teacher}"]
    if session.description:
        parts.append(session.description)
    parts.append(gettext("Salle : %(url)s") % {"url": room_page_url(session)})
    return "\n".join(parts)


def event_lines(session):
    host = settings.SITE_URL.split("//")[-1].split("/")[0] or "batchcodeia"
    lines = [
        "BEGIN:VEVENT",
        f"UID:live-{session.pk}@{host}",
        f"DTSTAMP:{_utc(timezone.now())}",
        f"DTSTART:{_utc(session.starts_at)}",
        f"DTEND:{_utc(session.ends_at)}",
        f"SUMMARY:{_esc(session.title)}",
        f"DESCRIPTION:{_esc(_description(session))}",
        f"LOCATION:{_esc(room_page_url(session))}",
        f"URL:{room_page_url(session)}",
        f"STATUS:{'CANCELLED' if session.cancelled else 'CONFIRMED'}",
        "BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:{_esc(session.title)}", "TRIGGER:-PT15M", "END:VALARM",
        "END:VEVENT",
    ]
    return lines


def calendar(sessions, name="Batch Code IA"):
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Batch Code IA//Seances//FR", "CALSCALE:GREGORIAN",
             "METHOD:PUBLISH", f"X-WR-CALNAME:{_esc(name)}"]
    for s in sessions:
        lines += event_lines(s)
    lines.append("END:VCALENDAR")
    return "\r\n".join(_fold(l) for l in lines) + "\r\n"


def add_links(session):
    """Liens Google Agenda et Outlook (web) pour une séance."""
    title, details, where = session.title, _description(session), room_page_url(session)
    google = "https://calendar.google.com/calendar/render?" + urlencode({
        "action": "TEMPLATE", "text": title, "details": details, "location": where,
        "dates": f"{_utc(session.starts_at)}/{_utc(session.ends_at)}"}, quote_via=quote)
    outlook = "https://outlook.live.com/calendar/0/deeplink/compose?" + urlencode({
        "path": "/calendar/action/compose", "rootPath": "/calendar/view/month", "subject": title, "body": details,
        "location": where, "startdt": session.starts_at.astimezone(dt_timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "enddt": session.ends_at.astimezone(dt_timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}, quote_via=quote)
    return {"google": google, "outlook": outlook}


def feed_token(user):
    return signing.dumps(user.pk, salt=SALT)


def user_from_feed_token(token):
    from django.contrib.auth import get_user_model
    try:
        pk = signing.loads(token, salt=SALT)
    except signing.BadSignature:
        return None
    return get_user_model().objects.filter(pk=pk, is_active=True).first()
