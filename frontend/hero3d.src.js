/* Scène 3D de la page d'accueil : ordinateur, cerveau en réseau de neurones, pastilles de langages,
   base de données. Si WebGL est indisponible, l'image de repli (hero.svg) reste affichée. */
import * as THREE from "three";

const BLUE = 0x2d7bff;
const GREEN = 0x35d07f;
const CYAN = 0x38d6c9;
const VIOLET = 0x7c5cff;

// Couleurs du cerveau : lumineuses sur fond sombre, foncées et contrastées sur fond clair.
const BRAIN_DARK = { core: 0xffffff, green: GREEN, cyan: CYAN, line: CYAN, lineOpacity: 0.34, pulse: 0xbafcf3, ring: CYAN };
const BRAIN_LIGHT = { core: 0x1e3a8a, green: 0x0f8a4f, cyan: 0x0b6f86, line: 0x1565a8, lineOpacity: 0.45, pulse: 0x2d7bff, ring: 0x1565a8 };
const isLight = () => document.documentElement.getAttribute("data-theme") === "light";

const host = document.getElementById("hero-3d");
if (host) {
  // La police est préchargée par la page : l'attente est courte, et bornée pour ne pas retarder la scène.
  const fontsReady =
    document.fonts && document.fonts.load
      ? Promise.race([document.fonts.load("800 64px Poppins"), new Promise((r) => setTimeout(r, 300))])
      : Promise.resolve();
  fontsReady.catch(() => {}).then(() => start(host));
}

/* ---------------------------------------------------------------- utilitaires */

function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function canvas(w, h) {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  return c;
}

function texture(c) {
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
}

function rgb(hex) {
  return `${(hex >> 16) & 255},${(hex >> 8) & 255},${hex & 255}`;
}

function glowTexture(hex) {
  const c = canvas(128, 128);
  const g = c.getContext("2d");
  const grad = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  grad.addColorStop(0, `rgba(${rgb(hex)},1)`);
  grad.addColorStop(0.3, `rgba(${rgb(hex)},.35)`);
  grad.addColorStop(1, `rgba(${rgb(hex)},0)`);
  g.fillStyle = grad;
  g.fillRect(0, 0, 128, 128);
  return texture(c);
}

function glowSprite(hex, size, opacity) {
  const sprite = new THREE.Sprite(
    new THREE.SpriteMaterial({
      map: glowTexture(hex), transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false,
    })
  );
  sprite.scale.set(size, size, 1);
  return sprite;
}

/** Boîte aux arêtes arrondies, étendue le long de Z (largeur w en X, hauteur h en Y, épaisseur d en Z). */
function roundedBox(w, h, d, r = 0.1) {
  const x = -w / 2;
  const y = -h / 2;
  const s = new THREE.Shape();
  s.moveTo(x + r, y);
  s.lineTo(x + w - r, y);
  s.quadraticCurveTo(x + w, y, x + w, y + r);
  s.lineTo(x + w, y + h - r);
  s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h);
  s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r);
  s.quadraticCurveTo(x, y, x + r, y);
  const bevel = Math.min(r * 0.4, d * 0.4);
  const g = new THREE.ExtrudeGeometry(s, {
    depth: d, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 4, curveSegments: 10,
  });
  g.translate(0, 0, -d / 2);
  return g;
}

/* ------------------------------------------------------------------ textures */

function screenTexture() {
  const w = 1100;
  const h = 660;
  const c = canvas(w, h);
  const g = c.getContext("2d");
  const bg = g.createLinearGradient(0, 0, w, h);
  bg.addColorStop(0, "#0e1a44");
  bg.addColorStop(1, "#070d29");
  g.fillStyle = bg;
  g.fillRect(0, 0, w, h);
  g.fillStyle = "#0a1233";
  g.fillRect(0, 0, w, 64);
  ["#ff5f57", "#febc2e", "#28c840"].forEach((col, i) => {
    g.fillStyle = col;
    g.beginPath();
    g.arc(38 + i * 34, 32, 10, 0, Math.PI * 2);
    g.fill();
  });
  g.fillStyle = "#8c99c8";
  g.font = "600 24px Inter, system-ui, sans-serif";
  g.fillText("apprendre.py", 160, 40);
  g.fillStyle = "rgba(45,123,255,.18)";
  g.fillRect(0, 64, w, 3);

  g.font = "600 34px ui-monospace, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace";
  const colors = { k: "#b49bff", n: "#e3e9ff", f: "#6ea8ff", s: "#5be39a", c: "#55639c" };
  const lines = [
    [["from ", "k"], ["batchcode ", "n"], ["import ", "k"], ["ia", "f"]],
    [["# un parcours sur mesure", "c"]],
    [["def ", "k"], ["apprendre", "f"], ["(sujet):", "n"]],
    [["    parcours = ", "n"], ["ia", "f"], [".plan(sujet)", "n"]],
    [["    for ", "k"], ["lecon ", "n"], ["in ", "k"], ["parcours:", "n"]],
    [["        lecon.", "n"], ["etudier", "f"], ["()", "n"]],
    [["        quiz = ", "n"], ["ia", "f"], [".quiz(lecon)", "n"]],
    [["    return ", "k"], ['"certificat"', "s"]],
  ];
  lines.forEach((parts, i) => {
    const y = 138 + i * 62;
    g.fillStyle = "#3a4885";
    g.fillText(String(i + 1).padStart(2, " "), 30, y);
    let x = 112;
    parts.forEach(([text, kind]) => {
      g.fillStyle = colors[kind];
      g.fillText(text, x, y);
      x += g.measureText(text).width;
    });
  });
  g.fillStyle = "#35d07f";
  g.fillRect(112 + g.measureText("    return \"certificat\"").width + 6, 138 + 7 * 62 - 30, 16, 36);
  return texture(c);
}

function circuitTexture() {
  const s = 1024;
  const c = canvas(s, s);
  const g = c.getContext("2d");
  const rnd = rng(11);
  g.fillStyle = "#0a1433";
  g.fillRect(0, 0, s, s);
  g.lineWidth = 3;
  for (let i = 0; i < 64; i++) {
    let x = rnd() * s;
    let y = rnd() * s;
    let horizontal = rnd() < 0.5;
    g.strokeStyle = `rgba(${rgb(rnd() < 0.7 ? BLUE : CYAN)},${0.25 + rnd() * 0.3})`;
    g.beginPath();
    g.moveTo(x, y);
    for (let k = 0; k < 4; k++) {
      const len = 50 + rnd() * 150;
      const sign = rnd() < 0.5 ? -1 : 1;
      if (horizontal) x += len * sign;
      else y += len * sign;
      g.lineTo(x, y);
      horizontal = !horizontal;
    }
    g.stroke();
    g.fillStyle = `rgba(${rgb(CYAN)},.75)`;
    g.beginPath();
    g.arc(x, y, 7, 0, Math.PI * 2);
    g.fill();
  }
  // bords transparents
  g.globalCompositeOperation = "destination-in";
  const fade = g.createRadialGradient(s / 2, s / 2, s * 0.18, s / 2, s / 2, s / 2);
  fade.addColorStop(0, "rgba(0,0,0,1)");
  fade.addColorStop(0.75, "rgba(0,0,0,.85)");
  fade.addColorStop(1, "rgba(0,0,0,0)");
  g.fillStyle = fade;
  g.fillRect(0, 0, s, s);
  return texture(c);
}

function labelTexture(text, hex, fontSize) {
  const s = 256;
  const c = canvas(s, s);
  const g = c.getContext("2d");
  g.fillStyle = "#0b1642";
  g.beginPath();
  g.roundRect(14, 14, s - 28, s - 28, 40);
  g.fill();
  g.strokeStyle = `rgb(${rgb(hex)})`;
  g.lineWidth = 7;
  g.stroke();
  g.fillStyle = `rgb(${rgb(hex)})`;
  g.font = `800 ${fontSize}px Poppins, Inter, system-ui, sans-serif`;
  g.textAlign = "center";
  g.textBaseline = "middle";
  g.fillText(text, s / 2, s / 2 + 8);
  return texture(c);
}

/* -------------------------------------------------------------------- objets */

function buildLaptop() {
  const laptop = new THREE.Group();
  const metal = new THREE.MeshStandardMaterial({ color: 0x1b2862, metalness: 0.75, roughness: 0.32 });
  const dark = new THREE.MeshStandardMaterial({ color: 0x0b1236, metalness: 0.5, roughness: 0.45 });

  const baseGeo = roundedBox(3.5, 2.4, 0.14, 0.14);
  baseGeo.rotateX(-Math.PI / 2);
  const base = new THREE.Mesh(baseGeo, metal);
  base.position.y = 0.09;
  laptop.add(base);

  // touches
  const keyGeo = new THREE.BoxGeometry(0.2, 0.05, 0.17);
  const keyMat = new THREE.MeshStandardMaterial({ color: 0x0a1030, metalness: 0.3, roughness: 0.5, emissive: 0x2d56d6, emissiveIntensity: 0.55 });
  const rows = 5;
  const cols = 13;
  const keys = new THREE.InstancedMesh(keyGeo, keyMat, rows * cols);
  const m = new THREE.Matrix4();
  let n = 0;
  for (let r = 0; r < rows; r++) {
    for (let col = 0; col < cols; col++) {
      m.setPosition(-1.4 + col * 0.233, 0.2, -0.6 + r * 0.215);
      keys.setMatrixAt(n++, m);
    }
  }
  laptop.add(keys);
  const pad = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.03, 0.55), dark);
  pad.position.set(0, 0.18, 0.88);
  laptop.add(pad);

  // couvercle + écran, articulé à l'arrière
  const hinge = new THREE.Group();
  hinge.position.set(0, 0.16, -1.15);
  hinge.rotation.x = -0.2;
  const lidGeo = roundedBox(3.5, 2.25, 0.09, 0.14);
  lidGeo.translate(0, 1.125, 0);
  hinge.add(new THREE.Mesh(lidGeo, metal));
  const screen = new THREE.Mesh(
    new THREE.PlaneGeometry(3.2, 1.98),
    new THREE.MeshBasicMaterial({ map: screenTexture(), toneMapped: false })
  );
  screen.position.set(0, 1.16, 0.1);
  hinge.add(screen);
  const halo = glowSprite(BLUE, 5.6, 0.32);
  halo.position.set(0, 1.1, -0.35);
  hinge.add(halo);
  laptop.add(hinge);
  return laptop;
}

function buildBrain() {
  const rnd = rng(5);
  const pts = [];

  /** Points répartis sur la surface d'un ellipsoïde plissé (circonvolutions). */
  function blob(cx, cy, cz, rx, ry, rz, count, fold, flatBottom = true) {
    for (let i = 0; i < count; i++) {
      const u = rnd() * 2 - 1;
      const t = rnd() * Math.PI * 2;
      const s = Math.sqrt(1 - u * u);
      let x = s * Math.cos(t);
      let y = u;
      let z = s * Math.sin(t);
      if (flatBottom && y < -0.4) y = -0.4 + (y + 0.4) * 0.5;
      const bumps =
        1 +
        fold * Math.sin(6.3 * x + 3.4 * y + cz) * Math.cos(4.6 * y - 2.7 * z) +
        fold * 0.7 * Math.sin(10.5 * x - 8 * z + cz * 2) +
        fold * 0.5 * Math.sin(13 * y + 5 * z);
      const depth = i % 7 === 0 ? 0.8 + rnd() * 0.15 : 1; // quelques neurones sous la surface
      pts.push(new THREE.Vector3(cx + rx * x * bumps * depth, cy + ry * y * bumps * depth, cz + rz * z * bumps * depth));
    }
  }
  [-1, 1].forEach((side) => {
    blob(0.0, 0.1, side * 0.5, 1.45, 0.95, 0.64, 300, 0.075); // hémisphère
    blob(0.35, -0.62, side * 0.62, 0.78, 0.32, 0.36, 70, 0.06, false); // lobe temporal
  });
  blob(-0.95, -0.78, 0, 0.55, 0.34, 0.62, 80, 0.05, false); // cervelet
  for (let i = 0; i < 16; i++) pts.push(new THREE.Vector3(-0.35 + rnd() * 0.22, -1.0 - i * 0.05, (rnd() - 0.5) * 0.22)); // tronc

  const adjacency = pts.map(() => []);
  const segments = [];
  for (let i = 0; i < pts.length; i++) {
    const near = [];
    for (let j = 0; j < pts.length; j++) {
      if (i === j) continue;
      const d = pts[i].distanceTo(pts[j]);
      if (d < 0.4) near.push([d, j]);
    }
    near.sort((a, b) => a[0] - b[0]);
    near.slice(0, 4).forEach(([, j]) => {
      if (!adjacency[i].includes(j)) {
        adjacency[i].push(j);
        adjacency[j].push(i);
        segments.push(pts[i], pts[j]);
      }
    });
  }

  const group = new THREE.Group();
  const lines = new THREE.LineSegments(
    new THREE.BufferGeometry().setFromPoints(segments),
    new THREE.LineBasicMaterial({ color: CYAN, transparent: true, opacity: 0.34, blending: THREE.AdditiveBlending, depthWrite: false })
  );
  group.add(lines);

  const colors = new Float32Array(pts.length * 3);
  const tint = new THREE.Color();
  function paintNodes(palette) {
    pts.forEach((_, i) => {
      tint.set(i % 7 === 0 ? palette.core : i % 3 === 0 ? palette.green : palette.cyan);
      colors.set([tint.r, tint.g, tint.b], i * 3);
    });
  }
  paintNodes(BRAIN_DARK);
  const nodeGeo = new THREE.BufferGeometry().setFromPoints(pts);
  nodeGeo.setAttribute("color", new THREE.BufferAttribute(colors, 3));
  const nodes = new THREE.Points(
    nodeGeo,
    new THREE.PointsMaterial({
      size: 0.13, map: glowTexture(0xffffff), vertexColors: true, transparent: true, depthWrite: false,
      blending: THREE.AdditiveBlending, sizeAttenuation: true,
    })
  );
  group.add(nodes);

  // impulsions lumineuses qui voyagent de neurone en neurone
  const pulses = Array.from({ length: 16 }, () => {
    const a = Math.floor(rnd() * pts.length);
    return { a, b: adjacency[a][0] ?? a, t: rnd(), speed: 0.6 + rnd() * 0.9 };
  });
  const pulseGeo = new THREE.BufferGeometry();
  pulseGeo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(pulses.length * 3), 3));
  const pulsePoints = new THREE.Points(
    pulseGeo,
    new THREE.PointsMaterial({
      size: 0.34, map: glowTexture(0xffffff), color: 0xbafcf3, transparent: true, depthWrite: false,
      blending: THREE.AdditiveBlending, sizeAttenuation: true,
    })
  );
  group.add(pulsePoints);
  const tmp = new THREE.Vector3();
  group.userData.update = (dt) => {
    const arr = pulseGeo.attributes.position.array;
    pulses.forEach((p, i) => {
      p.t += dt * p.speed;
      if (p.t >= 1) {
        p.t = 0;
        p.a = p.b;
        const next = adjacency[p.a];
        p.b = next.length ? next[Math.floor(Math.random() * next.length)] : p.a;
      }
      tmp.lerpVectors(pts[p.a], pts[p.b], p.t);
      arr[i * 3] = tmp.x;
      arr[i * 3 + 1] = tmp.y;
      arr[i * 3 + 2] = tmp.z;
    });
    pulseGeo.attributes.position.needsUpdate = true;
  };
  group.userData.update(0);
  const halo = glowSprite(CYAN, 5.4, 0.42);
  group.add(halo);

  /* En mode clair, le mélange additif disparaît sur le fond pâle : couleurs foncées et mélange normal. */
  group.userData.setTheme = (light) => {
    const palette = light ? BRAIN_LIGHT : BRAIN_DARK;
    const blending = light ? THREE.NormalBlending : THREE.AdditiveBlending;
    [lines, nodes, pulsePoints, halo].forEach((obj) => {
      obj.material.blending = blending;
      obj.material.needsUpdate = true;
    });
    lines.material.color.set(palette.line);
    lines.material.opacity = palette.lineOpacity;
    paintNodes(palette);
    nodeGeo.attributes.color.needsUpdate = true;
    nodes.material.size = light ? 0.15 : 0.13;
    pulsePoints.material.color.set(palette.pulse);
    halo.material.opacity = light ? 0.12 : 0.42;
  };
  return group;
}

function buildTile(text, hex, fontSize = 112) {
  const tile = new THREE.Group();
  const body = new THREE.Mesh(
    roundedBox(1, 1, 0.22, 0.18),
    new THREE.MeshStandardMaterial({ color: 0x0d1944, metalness: 0.6, roughness: 0.3, emissive: hex, emissiveIntensity: 0.22 })
  );
  tile.add(body);
  const label = new THREE.Mesh(
    new THREE.PlaneGeometry(1.02, 1.02),
    new THREE.MeshBasicMaterial({ map: labelTexture(text, hex, fontSize), transparent: true, toneMapped: false })
  );
  label.position.z = 0.19;
  tile.add(label);
  const glow = glowSprite(hex, 2.5, 0.4);
  glow.position.z = -0.3;
  tile.add(glow);
  return tile;
}

function buildDatabase() {
  const db = new THREE.Group();
  const body = new THREE.MeshStandardMaterial({ color: 0x1a2a68, metalness: 0.65, roughness: 0.32, emissive: BLUE, emissiveIntensity: 0.12 });
  const rim = new THREE.MeshBasicMaterial({ color: 0x8fa6ff, toneMapped: false });
  for (let i = 0; i < 3; i++) {
    const disc = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.62, 0.26, 56), body);
    disc.position.y = i * 0.36;
    db.add(disc);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.62, 0.014, 8, 64), rim);
    ring.rotation.x = Math.PI / 2;
    ring.position.y = i * 0.36 + 0.13;
    db.add(ring);
  }
  return db;
}

function buildParticles() {
  const rnd = rng(23);
  const count = 70;
  const pos = new Float32Array(count * 3);
  const col = new Float32Array(count * 3);
  const c = new THREE.Color();
  for (let i = 0; i < count; i++) {
    pos.set([(rnd() - 0.3) * 11, rnd() * 5.5, (rnd() - 0.5) * 6], i * 3);
    c.set(rnd() < 0.5 ? BLUE : GREEN);
    col.set([c.r, c.g, c.b], i * 3);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  geo.setAttribute("color", new THREE.BufferAttribute(col, 3));
  const points = new THREE.Points(
    geo,
    new THREE.PointsMaterial({ size: 0.11, vertexColors: true, transparent: true, opacity: 0.9, depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true })
  );
  points.userData.update = (dt) => {
    for (let i = 0; i < count; i++) {
      pos[i * 3 + 1] += dt * (0.12 + (i % 5) * 0.03);
      if (pos[i * 3 + 1] > 5.8) pos[i * 3 + 1] = 0;
    }
    geo.attributes.position.needsUpdate = true;
  };
  return points;
}

function buildPlatform() {
  const platform = new THREE.Group();
  const slab = new THREE.Mesh(
    new THREE.CylinderGeometry(4.7, 4.8, 0.18, 120),
    new THREE.MeshStandardMaterial({ color: 0x0b1538, metalness: 0.7, roughness: 0.45 })
  );
  slab.position.y = -0.09;
  platform.add(slab);
  const top = new THREE.Mesh(
    new THREE.CircleGeometry(4.66, 96),
    new THREE.MeshBasicMaterial({ map: circuitTexture(), transparent: true, toneMapped: false })
  );
  top.rotation.x = -Math.PI / 2;
  top.position.y = 0.004;
  platform.add(top);
  [4.72, 3.6, 2.5].forEach((radius, i) => {
    const ring = new THREE.Mesh(
      new THREE.TorusGeometry(radius, i === 0 ? 0.04 : 0.014, 10, 160),
      new THREE.MeshBasicMaterial({ color: i === 0 ? BLUE : CYAN, transparent: true, opacity: i === 0 ? 1 : 0.35, toneMapped: false })
    );
    ring.rotation.x = Math.PI / 2;
    ring.position.y = 0.006;
    platform.add(ring);
  });
  const floorGlow = glowSprite(BLUE, 10, 0.55);
  floorGlow.material.rotation = 0;
  floorGlow.position.set(0, -0.4, 0);
  platform.add(floorGlow);
  return platform;
}

/* --------------------------------------------------------------------- scène */

function start(host) {
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: "high-performance" });
  } catch (error) {
    host.classList.add("no-3d"); // WebGL refusé : on affiche l'image de repli
    return;
  }
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  // Sans ces vérifications, la compilation des shaders ne bloque plus le navigateur (gain de plusieurs centaines de ms).
  renderer.debug.checkShaderErrors = false;
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setClearColor(0x000000, 0);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.2;
  renderer.domElement.setAttribute("aria-hidden", "true");

  const scene = new THREE.Scene();
  const world = new THREE.Group();
  scene.add(world);

  scene.add(new THREE.HemisphereLight(0x7aa2ff, 0x0a1030, 1.1));
  const key = new THREE.DirectionalLight(0xffffff, 2.2);
  key.position.set(4, 9, 6);
  scene.add(key);
  const screenLight = new THREE.PointLight(BLUE, 60, 12, 2);
  screenLight.position.set(1.6, 2.2, 3.2);
  scene.add(screenLight);
  const greenLight = new THREE.PointLight(GREEN, 40, 11, 2);
  greenLight.position.set(5, 1.6, 3);
  scene.add(greenLight);
  const cyanLight = new THREE.PointLight(CYAN, 45, 9, 2);
  cyanLight.position.set(2.6, 3.6, 0.5);
  scene.add(cyanLight);

  world.add(buildPlatform());

  const laptop = buildLaptop();
  laptop.position.set(-0.75, 0, 0.35);
  laptop.rotation.y = 0.5;
  laptop.scale.setScalar(1.2);
  world.add(laptop);

  const brain = buildBrain();
  brain.position.set(3.0, 3.25, -1.2);
  brain.scale.setScalar(1.05);
  world.add(brain);
  const brainRings = [1.5, 2.2].map((radius, i) => {
    const ring = new THREE.Mesh(
      new THREE.TorusGeometry(radius, 0.018, 8, 120),
      new THREE.MeshBasicMaterial({ color: CYAN, transparent: true, opacity: i ? 0.25 : 0.7, toneMapped: false })
    );
    ring.rotation.x = Math.PI / 2;
    ring.position.set(3.0, 1.45, -1.2);
    world.add(ring);
    return ring;
  });

  const tiles = [
    { mesh: buildTile("PY", BLUE), at: [3.15, 0.75, 1.85], size: 1.0, phase: 0 },
    { mesh: buildTile("JS", GREEN), at: [4.15, 0.55, 0.55], size: 1.0, phase: 1.3 },
    { mesh: buildTile("DJ", GREEN, 100), at: [4.5, 0.3, -0.85], size: 0.85, phase: 2.1 },
    { mesh: buildTile("</>", BLUE, 92), at: [-3.5, 3.1, 0.2], size: 0.95, phase: 3.2 },
    { mesh: buildTile("IA", VIOLET), at: [-3.7, 1.3, 1.5], size: 0.8, phase: 4.4 },
  ];
  tiles.forEach((tile) => {
    tile.mesh.position.set(...tile.at);
    tile.mesh.scale.setScalar(tile.size);
    tile.mesh.rotation.set(-0.12, 0.62, 0);
    world.add(tile.mesh);
  });

  const db = buildDatabase();
  db.position.set(4.4, 1.5, -2.2);
  world.add(db);

  const particles = buildParticles();
  particles.position.set(-3, 0, -1);
  world.add(particles);

  const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 100);
  const target = new THREE.Vector3(0.9, 1.25, 0);
  const direction = new THREE.Vector3(0.62, 0.44, 0.78).normalize();

  function resize() {
    const w = host.clientWidth || 600;
    const h = host.clientHeight || 500;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    const distance = 19.5 * Math.max(1, 1.1 / camera.aspect);
    camera.position.copy(target).addScaledVector(direction, distance);
    camera.lookAt(target);
    camera.updateProjectionMatrix();
    if (reduced) render(0);
  }

  const pointer = { x: 0, y: 0 };
  const smooth = { x: 0, y: 0 };
  if (!reduced) {
    window.addEventListener("pointermove", (event) => {
      pointer.x = (event.clientX / window.innerWidth) * 2 - 1;
      pointer.y = (event.clientY / window.innerHeight) * 2 - 1;
    }, { passive: true });
  }

  let time = 0;
  function render(dt) {
    time += dt;
    smooth.x += (pointer.x - smooth.x) * 0.05;
    smooth.y += (pointer.y - smooth.y) * 0.05;
    world.rotation.y = -0.18 + smooth.x * 0.22;
    world.rotation.x = smooth.y * 0.06;

    brain.rotation.y = Math.sin(time * 0.4) * 0.75;
    brain.position.y = 3.25 + Math.sin(time * 0.9) * 0.09;
    brain.userData.update(dt);
    brainRings.forEach((ring, i) => {
      ring.material.opacity = (i ? 0.2 : 0.55) + 0.2 * Math.sin(time * 1.4 + i);
    });
    tiles.forEach((tile) => {
      tile.mesh.position.y = tile.at[1] + Math.sin(time * 1.1 + tile.phase) * 0.09;
      tile.mesh.rotation.z = Math.sin(time * 0.8 + tile.phase) * 0.04;
    });
    db.position.y = 1.5 + Math.sin(time * 0.9 + 1) * 0.07;
    particles.userData.update(dt);
    renderer.render(scene, camera);
  }

  function applyTheme() {
    const light = isLight();
    brain.userData.setTheme(light);
    brainRings.forEach((ring) => ring.material.color.set(light ? BRAIN_LIGHT.ring : BRAIN_DARK.ring));
    if (reduced && shown) render(0);
  }
  let shown = false;
  applyTheme();
  new MutationObserver(applyTheme).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });

  // Les shaders sont compilés en parallèle par le GPU (sans figer la page) avant le premier affichage.
  renderer.compileAsync(scene, camera).catch(() => {}).then(show);

  function show() {
    shown = true;
    host.appendChild(renderer.domElement);
    new ResizeObserver(resize).observe(host);
    resize();
    render(0.016);
    // Fondu : le canevas (opacité 0) apparaît au cadre suivant.
    requestAnimationFrame(() => {
      host.classList.remove("no-3d"); // la 3D arrive après le délai de secours : elle reprend la place
      host.classList.add("is-3d");
    });
    host.dataset.ready = "true";
    if (reduced) return;

    let visible = true;
    let last = performance.now();
    new IntersectionObserver((entries) => {
      visible = entries[0].isIntersecting;
    }).observe(host);
    function loop(now) {
      requestAnimationFrame(loop);
      const dt = Math.min((now - last) / 1000, 0.05);
      last = now;
      if (visible && !document.hidden) render(dt);
    }
    requestAnimationFrame(loop);
  }
}
