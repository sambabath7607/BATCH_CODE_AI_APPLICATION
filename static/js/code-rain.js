// Fond animé : colonnes de code coloré (Python, JavaScript, HTML, CSS, Django) qui défilent derrière le contenu.
(function () {
  var host = document.getElementById("code-rain");
  if (!host) return;

  var SNIPPETS = {
    python: [
      "def train(model, data):\n    for epoch in range(10):\n        loss = model.fit(data)\n        print(f\"epoch {epoch}: {loss:.3f}\")\n    return model",
      "import numpy as np\n\n# moyenne mobile\ndef smooth(values, k=3):\n    return np.convolve(values, np.ones(k) / k, \"valid\")",
      "class Student:\n    def __init__(self, name):\n        self.name = name\n        self.score = 0\n\n    def learn(self, xp):\n        self.score += xp",
      "squares = [n ** 2 for n in range(8) if n % 2 == 0]\nwith open(\"notes.txt\") as f:\n    lines = f.readlines()",
    ],
    js: [
      "const fetchCourses = async () => {\n  const res = await fetch(\"/api/courses/\");\n  return res.json();\n};",
      "document.querySelectorAll(\".card\")\n  .forEach((el, i) => {\n    el.style.animationDelay = `${i * 80}ms`;\n  });",
      "function debounce(fn, ms = 200) {\n  let t;\n  return (...args) => {\n    clearTimeout(t);\n    t = setTimeout(() => fn(...args), ms);\n  };\n}",
      "let total = cart.reduce((sum, item) => sum + item.price, 0);\nconsole.log(\"Total :\", total);",
    ],
    html: [
      "<section class=\"hero\">\n  <h1>Apprendre à coder</h1>\n  <p>Python, JavaScript et IA</p>\n  <a href=\"/formations\">Commencer</a>\n</section>",
      "<form method=\"post\">\n  <label for=\"email\">Courriel</label>\n  <input id=\"email\" type=\"email\">\n  <button type=\"submit\">Envoyer</button>\n</form>",
      "<ul class=\"menu\">\n  <li><a href=\"/\">Accueil</a></li>\n  <li><a href=\"/atelier\">Atelier</a></li>\n</ul>",
    ],
    css: [
      ".card {\n  display: grid;\n  gap: 16px;\n  padding: 24px;\n  border-radius: 14px;\n  background: var(--surface);\n}",
      "@media (max-width: 720px) {\n  .nav { flex-direction: column; }\n  h1 { font-size: 2rem; }\n}",
      ".btn:hover {\n  transform: translateY(-2px);\n  box-shadow: 0 8px 24px rgba(45, 123, 255, .4);\n}",
    ],
    django: [
      "class Course(models.Model):\n    title = models.CharField(max_length=200)\n    slug = models.SlugField(unique=True)\n    published = models.BooleanField(default=False)",
      "def course_list(request):\n    courses = Course.objects.filter(published=True)\n    return render(request, \"courses/list.html\", {\"courses\": courses})",
      "urlpatterns = [\n    path(\"\", views.home, name=\"home\"),\n    path(\"cours/<slug:slug>/\", views.detail),\n]",
      "{% for course in courses %}\n  <h3>{{ course.title }}</h3>\n{% empty %}\n  <p>Aucun cours.</p>\n{% endfor %}",
    ],
  };
  var LANGS = ["python", "js", "html", "django", "css"];

  var KEYWORDS = /\b(def|class|return|import|from|for|in|if|else|with|as|self|const|let|async|await|function|new|True|False|None|null)\b/g;

  function escapeHtml(s) {
    return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  // Coloration volontairement simple : commentaires, chaînes, balises, mots-clés, nombres.
  function highlight(code) {
    var out = "";
    var re = /(#[^\n]*|\/\/[^\n]*)|("(?:[^"\\\n]|\\.)*"|`[^`]*`)|(\{%[^%]*%\}|\{\{[^}]*\}\})|(<\/?[a-zA-Z][^>]*>)|([^#"`{<\/]+|.)/g;
    var m;
    while ((m = re.exec(code))) {
      if (m[1]) out += '<span class="c">' + escapeHtml(m[1]) + "</span>";
      else if (m[2]) out += '<span class="s">' + escapeHtml(m[2]) + "</span>";
      else if (m[3]) out += '<span class="t">' + escapeHtml(m[3]) + "</span>";
      else if (m[4]) out += '<span class="t">' + escapeHtml(m[4]) + "</span>";
      else out += escapeHtml(m[5])
        .replace(KEYWORDS, '<span class="k">$1</span>')
        .replace(/\b(\d+(?:\.\d+)?)\b/g, '<span class="n">$1</span>');
    }
    return out;
  }

  function column(index) {
    var lang = LANGS[index % LANGS.length];
    var list = SNIPPETS[lang];
    var html = "";
    // Plusieurs extraits mélangés pour que la colonne soit plus haute que l'écran.
    for (var i = 0; i < 6; i++) {
      var l = i % 2 ? LANGS[(index + i) % LANGS.length] : lang;
      var pool = SNIPPETS[l];
      html += '<pre class="lang-' + l + '">' + highlight(pool[(index + i) % pool.length]) + "</pre>";
    }
    var col = document.createElement("div");
    col.className = "code-rain-col" + (index % 2 ? " down" : "");
    var track = document.createElement("div");
    track.className = "code-rain-track";
    // Contenu doublé : la boucle se décale de 50 % pour un défilement sans à-coup.
    track.innerHTML = html + html;
    track.style.animationDuration = 60 + (index * 17) % 50 + "s";
    track.style.animationDelay = -((index * 23) % 40) + "s";
    col.appendChild(track);
    return col;
  }

  function build() {
    var count = Math.max(2, Math.ceil(window.innerWidth / 300));
    if (host.childElementCount === count) return;
    host.textContent = "";
    for (var i = 0; i < count; i++) host.appendChild(column(i));
  }

  build();
  var timer;
  window.addEventListener("resize", function () {
    clearTimeout(timer);
    timer = setTimeout(build, 250);
  });
})();
