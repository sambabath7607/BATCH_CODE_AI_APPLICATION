"""Messages traduits au moment de l'envoi, dans la langue du destinataire.

Usage : notify(user, Msg("Nouvelle vente : %(title)s", title=course.title), Msg("Vous gagnez %(a)s $.", a=x))
Le texte source est le français ; la traduction vient du catalogue `locale/en`.
Une chaîne ordinaire passée à notify() reste telle quelle (texte écrit par un utilisateur).
"""
from django.conf import settings
from django.utils import translation
from django.utils.functional import Promise


class Msg:
    def __init__(self, msgid, **params):
        self.msgid = msgid
        self.params = params

    def __str__(self):
        text = translation.gettext(self.msgid)
        if self.params:
            params = {k: (str(v) if isinstance(v, Promise) else v) for k, v in self.params.items()}
            text = text % params
        return text


def user_language(user):
    code = (getattr(user, "language", "") or settings.LANGUAGE_CODE)[:2]
    return code if code in dict(settings.LANGUAGES) else settings.LANGUAGE_CODE


def render_for(user, *items):
    """Rend chaque élément (Msg ou texte) dans la langue de `user`."""
    with translation.override(user_language(user)):
        return tuple(str(i) for i in items)


def localize_url(url, language=None):
    """Ajoute le préfixe de langue (`/en`) à une adresse interne ; le français n'en a pas."""
    language = language or translation.get_language() or settings.LANGUAGE_CODE
    language = language[:2]
    if (not url or not url.startswith("/") or url.startswith("//") or language == settings.LANGUAGE_CODE
            or language not in dict(settings.LANGUAGES) or url.startswith(("/admin", "/api", "/static", "/media", f"/{language}/"))):
        return url
    return f"/{language}{url}"
