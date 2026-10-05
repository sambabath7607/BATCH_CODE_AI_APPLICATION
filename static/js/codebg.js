/* Fond animé : lignes de code qui défilent doucement derrière toutes les pages. */
(function () {
  var cv = document.getElementById("code-bg");
  if (!cv || !cv.getContext) return;
  var ctx = cv.getContext("2d");
  var SNIPPETS = [
    "def hello(name):", "    return f\"Bonjour {name}\"", "for i in range(10):", "class Course(models.Model):",
    "const app = express();", "SELECT * FROM lessons;", "import django", "if (score >= 80) {", "  badge.unlock();", "}",
    "async function ask(q) {", "  await ai.reply(q);", "git commit -m \"ok\"", "print(\"Batch Code IA\")",
    "<div class=\"card\">", "npm run build", "x = [n**2 for n in data]", "return render(request, page)",
    "while True: learn()", "model.fit(X, y)", "pip install django", "let tests = 320;"
  ];
  var COLORS = ["31,139,255", "31,191,74", "139,75,232", "255,161,26"];
  var cols = [], W = 0, H = 0, raf = 0, last = 0, FS = 14, dpr = 1;

  function light() { return document.documentElement.getAttribute("data-theme") === "light"; }
  function resize() {
    dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    W = window.innerWidth; H = window.innerHeight;
    cv.width = W * dpr; cv.height = H * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    var n = Math.max(3, Math.floor(W / 260));
    cols = [];
    for (var i = 0; i < n; i++) {
      cols.push({
        x: (i + .15 + Math.random() * .7) * (W / n),
        y: Math.random() * H,
        speed: 14 + Math.random() * 18,
        color: COLORS[i % COLORS.length],
        start: Math.floor(Math.random() * SNIPPETS.length),
        len: 7 + Math.floor(Math.random() * 5)
      });
    }
  }
  function draw(t) {
    var dt = Math.min((t - last) / 1000, .1); last = t;
    ctx.clearRect(0, 0, W, H);
    ctx.font = FS + "px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace";
    var base = light() ? .17 : .26;
    cols.forEach(function (c) {
      c.y += c.speed * dt;
      if (c.y - c.len * (FS + 8) > H) { c.y = -20; c.start = Math.floor(Math.random() * SNIPPETS.length); }
      for (var k = 0; k < c.len; k++) {
        var y = c.y - k * (FS + 8);
        if (y < -FS || y > H + FS) continue;
        var fade = 1 - k / c.len;
        ctx.fillStyle = "rgba(" + c.color + "," + (base * fade).toFixed(3) + ")";
        ctx.fillText(SNIPPETS[(c.start + k) % SNIPPETS.length], c.x, y);
      }
    });
    raf = requestAnimationFrame(draw);
  }
  function start() { if (!raf) { last = performance.now(); raf = requestAnimationFrame(draw); } }
  function stop() { if (raf) { cancelAnimationFrame(raf); raf = 0; } }
  resize();
  window.addEventListener("resize", resize);
  document.addEventListener("visibilitychange", function () { document.hidden ? stop() : start(); });
  start();
})();
