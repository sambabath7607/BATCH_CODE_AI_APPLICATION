"""Affichage du texte d'une leçon : paragraphes simples, et blocs de code colorés.

Dans le contenu d'une leçon, un bloc commence par une ligne ```python, ```code, ```syntaxe, ```html, ```css, ```javascript, ```bash,
```dockerfile, ```yaml
ou ```tableau et finit par ``` :
• python, code et syntaxe : code coloré (Pygments) ; seuls les blocs python (exemples complets) sont exécutés
  par les tests ; code sert aux extraits qui ne tournent pas seuls (variable définie ailleurs, saisie input()) ;
• html : gabarit HTML / Django ({% %}, {{ }}) ; css : feuille de style ; javascript : script ; bash : commandes du terminal ; dockerfile et yaml : Docker et Compose ;
• tableau : texte à chasse fixe, sans couleur (tableaux du PDF) ;
• definition : encadré, la première ligne est le mot-clé (en orange), la suite est sa définition.
Le reste est affiché comme avant (paragraphes et retours à la ligne), toujours échappé.
"""
import re

from django import template
from django.template.defaultfilters import linebreaks_filter
from django.utils.html import escape
from django.utils.safestring import mark_safe
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import BashLexer, CssLexer, DockerLexer, HtmlDjangoLexer, JavascriptLexer, PythonLexer, YamlLexer

register = template.Library()

BLOC = re.compile(r"^```(python|code|syntaxe|html|css|javascript|bash|dockerfile|yaml|tableau|definition)[ \t]*\n(.*?)\n```[ \t]*$", re.S | re.M)
FORMAT = HtmlFormatter(nowrap=True)
LEXERS = {"html": HtmlDjangoLexer, "css": CssLexer, "javascript": JavascriptLexer, "bash": BashLexer,
          "dockerfile": DockerLexer, "yaml": YamlLexer}  # les autres genres sont du Python


def blocs(contenu):
    """Découpe le contenu en (genre, texte) : genre vaut "texte", "python", "code", "syntaxe", "html", "css", "javascript", "bash", "dockerfile", "yaml" ou "tableau"."""
    morceaux, debut = [], 0
    for m in BLOC.finditer(contenu or ""):
        if m.start() > debut:
            morceaux.append(("texte", contenu[debut:m.start()]))
        morceaux.append((m.group(1), m.group(2)))
        debut = m.end()
    if debut < len(contenu or ""):
        morceaux.append(("texte", contenu[debut:]))
    return morceaux


@register.filter
def lecon_html(contenu):
    html = []
    for genre, texte in blocs(contenu):
        if genre == "texte":
            if texte.strip():
                html.append(linebreaks_filter(texte.strip("\n"), autoescape=True))
        elif genre == "definition":
            mot, _, explication = texte.partition("\n")
            html.append(f'<div class="lecon-definition"><p class="lecon-mot">{escape(mot.strip())}</p>'
                        f'{linebreaks_filter(explication.strip(), autoescape=True)}</div>')
        elif genre == "tableau":
            html.append(f'<pre class="lecon-code lecon-tableau">{escape(texte)}</pre>')
        else:
            code = highlight(texte, LEXERS.get(genre, PythonLexer)(), FORMAT)
            html.append(f'<pre class="lecon-code lecon-{genre}"><code>{code}</code></pre>')
    return mark_safe("".join(html))
