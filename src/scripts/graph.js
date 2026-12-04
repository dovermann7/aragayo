/* Full Interactive Force-Directed Knowledge Graph */
document.addEventListener("DOMContentLoaded", async () => {
  const canvas = document.getElementById("knowledge-graph-canvas");
  const tooltip = document.getElementById("graph-tooltip");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const lang = document.body.dataset.lang || "ko";

  let raw = { nodes: [], edges: [] };
  try {
    const res = await fetch(`/data/graph-${lang}.json`);
    raw = await res.json();
  } catch {
    return;
  }

  let W = 900;
  let H = 580;
  const resize = () => {
    const rect = canvas.parentElement.getBoundingClientRect();
    W = rect.width;
    H = rect.height;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = W * dpr;
    canvas.height = H * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  };
  resize();
  window.addEventListener("resize", resize);

  const activeDomains = new Set(["cosmology", "mathematics", "humanities", "synthesis"]);
  document.querySelectorAll(".graph-legend-item").forEach((btn) => {
    btn.addEventListener("click", () => {
      const dom = btn.dataset.domain;
      if (activeDomains.has(dom)) activeDomains.delete(dom);
      else activeDomains.add(dom);
      btn.classList.toggle("active", activeDomains.has(dom));
    });
  });

  const nodes = raw.nodes.map((n, i) => {
    const a = (i / Math.max(1, raw.nodes.length)) * Math.PI * 2;
    return {
      ...n,
      x: W / 2 + Math.cos(a) * Math.min(W, H) * 0.28,
      y: H / 2 + Math.sin(a) * Math.min(W, H) * 0.28,
      vx: 0,
      vy: 0,
      r: Math.min(16, 8 + (n.degree || 0) * 1.8),
    };
  });
  const byId = Object.fromEntries(nodes.map((n) => [n.id, n]));
  const edges = raw.edges
    .map((e) => ({ s: byId[e.source], t: byId[e.target] }))
    .filter((e) => e.s && e.t);

  let dragging = null;
  let hovered = null;
  let dragMoved = false;

  const getMouse = (e) => {
    const rect = canvas.getBoundingClientRect();
    return { x: e.clientX - rect.left, y: e.clientY - rect.top };
  };

  canvas.addEventListener("mousedown", (e) => {
    const { x, y } = getMouse(e);
    dragging = nodes.find((n) => activeDomains.has(n.domain) && Math.hypot(n.x - x, n.y - y) <= n.r + 6) || null;
    dragMoved = false;
  });

  canvas.addEventListener("mousemove", (e) => {
    const { x, y } = getMouse(e);
    if (dragging) {
      dragging.x = x;
      dragging.y = y;
      dragging.vx = 0;
      dragging.vy = 0;
      dragMoved = true;
      return;
    }
    hovered = nodes.find((n) => activeDomains.has(n.domain) && Math.hypot(n.x - x, n.y - y) <= n.r + 6) || null;
    canvas.style.cursor = hovered ? "pointer" : "grab";
    if (tooltip) {
      if (hovered) {
        tooltip.hidden = false;
        tooltip.innerHTML = `<strong style="color:${hovered.color}">${hovered.domainLabel}</strong><div style="font-weight:600;margin:3px 0">${hovered.title}</div><div style="opacity:.8">${hovered.summary}</div>`;
        tooltip.style.left = `${Math.min(W - 290, x + 16)}px`;
        tooltip.style.top = `${Math.min(H - 120, y + 16)}px`;
      } else {
        tooltip.hidden = true;
      }
    }
  });

  window.addEventListener("mouseup", () => {
    if (dragging && !dragMoved && dragging.url) {
      window.location.href = dragging.url;
    }
    dragging = null;
  });

  const step = () => {
    const visible = nodes.filter((n) => activeDomains.has(n.domain));

    // Repulsion
    for (let i = 0; i < visible.length; i++) {
      for (let j = i + 1; j < visible.length; j++) {
        const a = visible[i];
        const b = visible[j];
        let dx = b.x - a.x;
        let dy = b.y - a.y;
        let dist = Math.hypot(dx, dy) || 1;
        let force = 3200 / (dist * dist);
        let fx = (dx / dist) * force;
        let fy = (dy / dist) * force;
        a.vx -= fx;
        a.vy -= fy;
        b.vx += fx;
        b.vy += fy;
      }
    }

    // Spring attraction
    edges.forEach((e) => {
      if (!activeDomains.has(e.s.domain) || !activeDomains.has(e.t.domain)) return;
      const dx = e.t.x - e.s.x;
      const dy = e.t.y - e.s.y;
      const dist = Math.hypot(dx, dy) || 1;
      const targetDist = 145;
      const f = (dist - targetDist) * 0.012;
      const fx = (dx / dist) * f;
      const fy = (dy / dist) * f;
      e.s.vx += fx;
      e.s.vy += fy;
      e.t.vx -= fx;
      e.t.vy -= fy;
    });

    // Center gravity & integrate
    visible.forEach((n) => {
      if (n === dragging) return;
      n.vx += (W / 2 - n.x) * 0.0022;
      n.vy += (H / 2 - n.y) * 0.0022;
      n.vx *= 0.86;
      n.vy *= 0.86;
      n.x = Math.max(36, Math.min(W - 36, n.x + n.vx));
      n.y = Math.max(36, Math.min(H - 36, n.y + n.vy));
    });

    const dark = document.documentElement.getAttribute("data-theme") === "dark";
    ctx.fillStyle = dark ? "#171d27" : "#ffffff";
    ctx.fillRect(0, 0, W, H);

    // Draw edges
    edges.forEach((e) => {
      if (!activeDomains.has(e.s.domain) || !activeDomains.has(e.t.domain)) return;
      const hi = hovered && (e.s === hovered || e.t === hovered);
      ctx.strokeStyle = hi
        ? dark
          ? "rgba(140, 180, 245, 0.72)"
          : "rgba(44, 70, 117, 0.65)"
        : dark
        ? "rgba(235, 231, 221, 0.16)"
        : "rgba(27, 26, 23, 0.15)";
      ctx.lineWidth = hi ? 2.2 : 1.1;
      ctx.beginPath();
      ctx.moveTo(e.s.x, e.s.y);
      ctx.lineTo(e.t.x, e.t.y);
      ctx.stroke();
    });

    // Draw nodes
    visible.forEach((n) => {
      const isHov = hovered === n;
      ctx.beginPath();
      ctx.arc(n.x, n.y, isHov ? n.r + 3 : n.r, 0, Math.PI * 2);
      ctx.fillStyle = n.color;
      ctx.fill();
      ctx.lineWidth = isHov ? 2.5 : 1.5;
      ctx.strokeStyle = dark ? "#0f1218" : "#faf8f4";
      ctx.stroke();

      ctx.font = `${isHov ? "600 " : "500 "}12px Inter, sans-serif`;
      ctx.fillStyle = dark ? "#ebe7dd" : "#1b1a17";
      ctx.textAlign = "center";
      ctx.fillText(n.title, n.x, n.y + n.r + 16);
    });

    requestAnimationFrame(step);
  };
  step();
});
