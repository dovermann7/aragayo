/* Mini Knowledge Constellation for Home Hero */
document.addEventListener("DOMContentLoaded", async () => {
  const canvas = document.getElementById("hero-constellation");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const lang = document.body.dataset.lang || "ko";

  let data = { nodes: [], edges: [] };
  try {
    const res = await fetch(`/data/graph-${lang}.json`);
    data = await res.json();
  } catch {
    return;
  }

  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const W = 460;
  const H = 360;
  canvas.width = W * dpr;
  canvas.height = H * dpr;
  ctx.scale(dpr, dpr);

  const nodes = data.nodes.map((n, i) => {
    const angle = (i / Math.max(1, data.nodes.length)) * Math.PI * 2;
    const radius = 95 + (i % 3) * 32;
    return {
      ...n,
      bx: W / 2 + Math.cos(angle) * radius,
      by: H / 2 + Math.sin(angle) * radius * 0.78,
      x: W / 2,
      y: H / 2,
      phase: i * 1.15,
      r: Math.min(11, 5.5 + (n.degree || 0) * 1.2),
    };
  });

  const byId = Object.fromEntries(nodes.map((n) => [n.id, n]));
  const edges = data.edges
    .map((e) => ({ s: byId[e.source], t: byId[e.target] }))
    .filter((e) => e.s && e.t);

  let hovered = null;
  let tick = 0;

  const getColors = () => {
    const dark = document.documentElement.getAttribute("data-theme") === "dark";
    return {
      bg: dark ? "#151a23" : "#f3efe7",
      line: dark ? "rgba(235, 231, 221, 0.14)" : "rgba(27, 26, 23, 0.13)",
      lineHi: dark ? "rgba(140, 180, 245, 0.55)" : "rgba(44, 70, 117, 0.52)",
      text: dark ? "#ebe7dd" : "#1b1a17",
      ring: dark ? "rgba(255,255,255,0.06)" : "rgba(27,26,23,0.05)",
    };
  };

  canvas.addEventListener("mousemove", (e) => {
    const rect = canvas.getBoundingClientRect();
    const mx = ((e.clientX - rect.left) / rect.width) * W;
    const my = ((e.clientY - rect.top) / rect.height) * H;
    hovered = nodes.find((n) => Math.hypot(n.x - mx, n.y - my) < n.r + 7) || null;
    canvas.style.cursor = hovered ? "pointer" : "default";
  });

  canvas.addEventListener("click", () => {
    if (hovered && hovered.url) window.location.href = hovered.url;
  });

  const draw = () => {
    tick += 0.008;
    const c = getColors();
    ctx.fillStyle = c.bg;
    ctx.fillRect(0, 0, W, H);

    // Subtle astrolabe orbital rings
    ctx.strokeStyle = c.ring;
    ctx.lineWidth = 1;
    [68, 122, 168].forEach((rad) => {
      ctx.beginPath();
      ctx.ellipse(W / 2, H / 2, rad, rad * 0.78, 0, 0, Math.PI * 2);
      ctx.stroke();
    });

    nodes.forEach((n) => {
      n.x = n.bx + Math.cos(tick + n.phase) * 7;
      n.y = n.by + Math.sin(tick * 0.9 + n.phase) * 6;
    });

    edges.forEach((e) => {
      const hi = hovered && (e.s === hovered || e.t === hovered);
      ctx.strokeStyle = hi ? c.lineHi : c.line;
      ctx.lineWidth = hi ? 1.8 : 1;
      ctx.beginPath();
      ctx.moveTo(e.s.x, e.s.y);
      ctx.lineTo(e.t.x, e.t.y);
      ctx.stroke();
    });

    nodes.forEach((n) => {
      const isHov = hovered === n;
      ctx.beginPath();
      ctx.arc(n.x, n.y, isHov ? n.r + 2.5 : n.r, 0, Math.PI * 2);
      ctx.fillStyle = n.color;
      ctx.fill();
      if (isHov) {
        ctx.strokeStyle = c.text;
        ctx.lineWidth = 1.6;
        ctx.stroke();
      }
      ctx.font = `${isHov ? "600 " : "500 "}11px Inter, sans-serif`;
      ctx.fillStyle = c.text;
      ctx.textAlign = "center";
      const label = n.title.length > 16 ? n.title.slice(0, 15) + "…" : n.title;
      ctx.fillText(label, n.x, n.y + n.r + 14);
    });

    requestAnimationFrame(draw);
  };
  draw();
});
