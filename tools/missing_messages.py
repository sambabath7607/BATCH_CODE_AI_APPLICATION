"""Liste les textes français du code Python (gettext, gettext_lazy, Msg) absents du catalogue anglais."""
import ast, glob, os, sys
from babel.messages.pofile import read_po

root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
cat = read_po(open(os.path.join(root, "locale/en/LC_MESSAGES/django.po"), "rb"))
known = {m.id for m in cat if m.id and m.string}
names = {"gettext", "gettext_lazy", "_", "Msg", "ngettext"}
missing = {}
for path in glob.glob(os.path.join(root, "**/*.py"), recursive=True):
    if any(x in path for x in ("node_modules", "/migrations/", "/tests/", "/tools/")):
        continue
    tree = ast.parse(open(path, encoding="utf8").read())
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            f = node.func
            n = f.id if isinstance(f, ast.Name) else getattr(f, "attr", "")
            if n in names and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                if node.args[0].value not in known:
                    missing[node.args[0].value] = os.path.relpath(path, root)
import re
for path in glob.glob(os.path.join(root, "templates/**/*.html"), recursive=True):
    text = open(path, encoding="utf8").read()
    for m in re.finditer(r"\{%\s*trans\s+(?:\"((?:[^\"\\]|\\.)*)\"|'((?:[^'\\]|\\.)*)')", text):
        t = m.group(1) if m.group(1) is not None else m.group(2)
        t = t.replace("%", "%%")  # Django cherche les textes de {% trans %} avec les % doublés
        if t not in known:
            missing[t] = os.path.relpath(path, root)
for k, v in missing.items():
    print(f"{v}\t{k!r}")
print(len(missing), "manquants", file=sys.stderr)
