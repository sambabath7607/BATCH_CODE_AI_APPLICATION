"""Markdown simple et sûr pour le blog et la documentation.

Tout le texte est d'abord échappé (aucun HTML brut ne passe), puis ces éléments sont convertis :
titres (## / ###), paragraphes, listes (- ou 1.), **gras**, *italique*, `code`, blocs ```code```,
liens [texte](https://… ou /chemin) — les autres schémas (javascript:, data:…) sont refusés.
"""
import re

from django.utils.html import escape
from django.utils.safestring import mark_safe

LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
SAFE_URL = re.compile(r"^(https?://|/|#|mailto:)", re.I)


def _inline(text):
    text = escape(text)
    codes = []

    def keep_code(match):
        codes.append(f"<code>{match.group(1)}</code>")
        return f"\x00{len(codes) - 1}\x00"

    text = re.sub(r"`([^`]+)`", keep_code, text)

    def link(match):
        label, url = match.group(1), match.group(2).replace("&amp;", "&")
        if not SAFE_URL.match(url):
            return label
        external = url.lower().startswith("http")
        rel = ' rel="noopener" target="_blank"' if external else ""
        return f'<a href="{escape(url)}"{rel}>{label}</a>'

    text = LINK.sub(link, text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", text)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], text)


def render(source):
    """Rendu HTML sûr : tout le texte est échappé avant la conversion (voir _inline)."""
    lines = (source or "").replace("\r\n", "\n").split("\n")
    out, paragraph, list_items, list_tag = [], [], [], None
    in_code, code_lines, code_lang = False, [], ""

    def flush_paragraph():
        if paragraph:
            out.append(f"<p>{_inline(' '.join(paragraph))}</p>")
            paragraph.clear()

    def flush_list():
        nonlocal list_tag
        if list_items:
            out.append(f"<{list_tag}>" + "".join(f"<li>{_inline(i)}</li>" for i in list_items) + f"</{list_tag}>")
            list_items.clear()
        list_tag = None

    for line in lines:
        if line.strip().startswith("```"):
            if in_code:
                cls = f' class="language-{escape(code_lang)}"' if code_lang else ""
                out.append(f"<pre><code{cls}>{escape(chr(10).join(code_lines))}</code></pre>")
                in_code, code_lines = False, []
            else:
                flush_paragraph()
                flush_list()
                in_code, code_lang = True, re.sub(r"[^a-z0-9_+-]", "", line.strip()[3:].lower())
            continue
        if in_code:
            code_lines.append(line)
            continue
        stripped = line.strip()
        heading = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        bullet = re.match(r"^[-*]\s+(.*)$", stripped)
        number = re.match(r"^\d+[.)]\s+(.*)$", stripped)
        if heading:
            flush_paragraph()
            flush_list()
            level = min(4, max(2, len(heading.group(1))))  # « # » et « ## » donnent h2 : le h1 est le titre de la page
            out.append(f"<h{level}>{_inline(heading.group(2))}</h{level}>")
        elif bullet or number:
            flush_paragraph()
            tag = "ul" if bullet else "ol"
            if list_tag and list_tag != tag:
                flush_list()
            list_tag = tag
            list_items.append((bullet or number).group(1))
        elif not stripped:
            flush_paragraph()
            flush_list()
        else:
            flush_list()
            paragraph.append(stripped)
    if in_code:
        out.append(f"<pre><code>{escape(chr(10).join(code_lines))}</code></pre>")
    flush_paragraph()
    flush_list()
    return mark_safe("\n".join(out))  # nosec B308 B703


def headings(source):
    """Titres de niveau 2 (pour une table des matières)."""
    return [m.group(1).strip() for m in re.finditer(r"^#{1,2}\s+(.+)$", source or "", re.M)]
