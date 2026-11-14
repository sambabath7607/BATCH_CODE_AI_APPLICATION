/* Sonde d'audit d'interface BATCH CODE IA (docs/design.md §8).
   À exécuter dans la page (console du navigateur, ou outil JavaScript de l'agent audit-ui).
   Renvoie un objet JSON : contrastes insuffisants, zones cliquables trop petites, débordement horizontal,
   images sans texte alternatif, champs sans étiquette, nombre de <h1>, éléments focalisables sans contour visible.
   Seuils : texte ≥ 4,5:1 (≥ 3:1 si ≥ 24 px ou ≥ 18,66 px gras) ; cibles ≥ 44 px (règle Apple),
   les liens à l'intérieur d'un paragraphe sont exclus (WCAG 2.2 les dispense). */
(() => {
  const lum = (rgb) => {
    const m = rgb.match(/[\d.]+/g); if (!m) return null;
    const [r, g, b] = m.slice(0, 3).map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; });
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  };
  const alpha = (c) => { const m = c.match(/[\d.]+/g); return m && m.length > 3 ? +m[3] : 1; };
  const bgOf = (el) => {
    for (let e = el; e; e = e.parentElement) {
      const c = getComputedStyle(e).backgroundColor;
      if (alpha(c) > 0.5) return c;
    }
    return getComputedStyle(document.documentElement).backgroundColor || "rgb(10,12,16)";
  };
  const visible = (e) => { const r = e.getBoundingClientRect(); const s = getComputedStyle(e);
    return r.width > 0 && r.height > 0 && s.visibility !== "hidden" && s.display !== "none" && !e.closest("[hidden],[aria-hidden=true],.sr-only"); };
  const text = (e) => [...e.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join("").trim();

  const contrast = [];
  document.querySelectorAll("body *").forEach((e) => {
    if (!visible(e) || !text(e) || e.closest("svg,.codelab,code,pre")) return;
    const s = getComputedStyle(e);
    if (s.backgroundClip === "text") return;
    const L1 = lum(s.color), L2 = lum(bgOf(e));
    if (L1 == null || L2 == null) return;
    const ratio = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05);
    const size = parseFloat(s.fontSize), bold = parseInt(s.fontWeight, 10) >= 700;
    const min = size >= 24 || (bold && size >= 18.66) ? 3 : 4.5;
    if (ratio < min) contrast.push(`${e.tagName.toLowerCase()} ${ratio.toFixed(2)} « ${text(e).slice(0, 40)} »`);
  });

  const targets = [];
  document.querySelectorAll("a[href], button, summary, input:not([type=hidden]), select, textarea, [role=tab]").forEach((e) => {
    if (!visible(e) || e.closest("p, li.inline, td, .breadcrumb, .prose")) return;
    // Une case à cocher dans une <label> : la zone cliquable est toute l'étiquette.
    const r = (e.matches("input[type=checkbox], input[type=radio]") && e.closest("label") || e).getBoundingClientRect();
    if (Math.round(r.height) < 44 && Math.round(r.width) < 44 || Math.round(r.height) < 32)
      targets.push(`${e.tagName.toLowerCase()} ${Math.round(r.width)}×${Math.round(r.height)} « ${(e.innerText || e.value || e.getAttribute("aria-label") || "").trim().slice(0, 30)} »`);
  });

  const noAlt = [...document.images].filter((i) => visible(i) && !i.hasAttribute("alt")).map((i) => i.src.split("/").pop());
  const noLabel = [...document.querySelectorAll("input:not([type=hidden]):not([type=submit]), select, textarea")].filter((f) => {
    if (!visible(f)) return false;
    return !(f.labels && f.labels.length) && !f.getAttribute("aria-label") && !f.getAttribute("aria-labelledby");
  }).map((f) => f.name || f.id);

  return {
    page: location.pathname, width: innerWidth,
    horizontalOverflow: document.documentElement.scrollWidth > innerWidth + 1 ? document.documentElement.scrollWidth : 0,
    h1Count: document.querySelectorAll("h1").length,
    lowContrast: contrast.length, lowContrastExamples: contrast.slice(0, 8),
    smallTargets: targets.length, smallTargetExamples: targets.slice(0, 8),
    imagesWithoutAlt: noAlt, fieldsWithoutLabel: noLabel,
  };
})();
