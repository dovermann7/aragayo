/* Interactive Labs for Atlas Page: Geometric Algebra Rotor & Topology Torus */
document.addEventListener("DOMContentLoaded", () => {
  // 1. Geometric Algebra Rotor Lab
  const rotorCanvas = document.getElementById("rotor-canvas");
  const angleInput = document.getElementById("rotor-angle");
  const angleVal = document.getElementById("rotor-angle-val");
  const formulaEl = document.getElementById("rotor-formula");

  if (rotorCanvas && angleInput) {
    const ctx = rotorCanvas.getContext("2d");
    const drawRotor = () => {
      const deg = Number(angleInput.value);
      const rad = (deg * Math.PI) / 180;
      const half = rad / 2;
      if (angleVal) angleVal.textContent = `${deg}°`;
      if (formulaEl) {
        const c = Math.cos(half).toFixed(2);
        const s = Math.sin(half).toFixed(2);
        formulaEl.textContent = `R = ${c} − ${s} e₁₂`;
      }

      const dark = document.documentElement.getAttribute("data-theme") === "dark";
      const W = rotorCanvas.width;
      const H = rotorCanvas.height;
      const cx = W / 2;
      const cy = H / 2;
      const R = 112;

      ctx.fillStyle = dark ? "#151a23" : "#f3efe7";
      ctx.fillRect(0, 0, W, H);

      // Grid circle & axes
      ctx.strokeStyle = dark ? "rgba(255,255,255,0.08)" : "rgba(27,26,23,0.1)";
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.arc(cx, cy, R, 0, Math.PI * 2);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(cx - R - 24, cy);
      ctx.lineTo(cx + R + 24, cy);
      ctx.moveTo(cx, cy - R - 20);
      ctx.lineTo(cx, cy + R + 20);
      ctx.stroke();

      // Reflection plane 2 (angle = theta/2)
      ctx.setLineDash([5, 5]);
      ctx.strokeStyle = dark ? "rgba(223, 161, 103, 0.55)" : "rgba(154, 91, 37, 0.55)";
      ctx.beginPath();
      ctx.moveTo(cx - Math.cos(half) * (R + 20), cy + Math.sin(half) * (R + 20));
      ctx.lineTo(cx + Math.cos(half) * (R + 20), cy - Math.sin(half) * (R + 20));
      ctx.stroke();
      ctx.setLineDash([]);

      // Angle arc
      ctx.beginPath();
      ctx.arc(cx, cy, 38, 0, -rad, true);
      ctx.strokeStyle = dark ? "#8cb4f5" : "#2c4675";
      ctx.lineWidth = 2;
      ctx.stroke();

      const drawVec = (ang, color, label) => {
        const vx = cx + Math.cos(ang) * R;
        const vy = cy - Math.sin(ang) * R;
        ctx.strokeStyle = color;
        ctx.fillStyle = color;
        ctx.lineWidth = 2.6;
        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.lineTo(vx, vy);
        ctx.stroke();
        ctx.beginPath();
        ctx.arc(vx, vy, 5, 0, Math.PI * 2);
        ctx.fill();
        ctx.font = "600 13px JetBrains Mono, monospace";
        ctx.fillText(label, vx + 10, vy - 6);
      };

      drawVec(0.25, dark ? "#a39e93" : "#6b655c", "v");
      drawVec(0.25 + rad, dark ? "#8cb4f5" : "#2c4675", "RvR̃");
    };

    angleInput.addEventListener("input", drawRotor);
    window.addEventListener("aragayo-theme-change", drawRotor);
    drawRotor();
  }

  // 2. Topology Torus Wireframe Lab
  const torusCanvas = document.getElementById("torus-canvas");
  const speedInput = document.getElementById("torus-speed");
  const ratioInput = document.getElementById("torus-ratio");

  if (torusCanvas && speedInput && ratioInput) {
    const ctx = torusCanvas.getContext("2d");
    let t = 0;

    const renderTorus = () => {
      const speed = Number(speedInput.value) * 0.0012;
      const rRatio = Number(ratioInput.value) / 100;
      t += speed;

      const dark = document.documentElement.getAttribute("data-theme") === "dark";
      const W = torusCanvas.width;
      const H = torusCanvas.height;
      ctx.fillStyle = dark ? "#151a23" : "#f3efe7";
      ctx.fillRect(0, 0, W, H);

      const R = 96;
      const r = R * rRatio;
      const uSteps = 26;
      const vSteps = 14;
      const cosA = Math.cos(t * 0.8);
      const sinA = Math.sin(t * 0.8);
      const cosB = Math.cos(0.62 + Math.sin(t * 0.4) * 0.25);
      const sinB = Math.sin(0.62 + Math.sin(t * 0.4) * 0.25);

      const project = (u, v) => {
        const x0 = (R + r * Math.cos(v)) * Math.cos(u);
        const y0 = (R + r * Math.cos(v)) * Math.sin(u);
        const z0 = r * Math.sin(v);
        const x1 = x0 * cosA - y0 * sinA;
        const y1 = x0 * sinA + y0 * cosA;
        const y2 = y1 * cosB - z0 * sinB;
        const z2 = y1 * sinB + z0 * cosB;
        const scale = 340 / (360 - z2);
        return { x: W / 2 + x1 * scale, y: H / 2 + y2 * scale, z: z2 };
      };

      ctx.lineWidth = 1.15;
      for (let i = 0; i < uSteps; i++) {
        const u = (i / uSteps) * Math.PI * 2;
        ctx.beginPath();
        for (let j = 0; j <= vSteps; j++) {
          const v = (j / vSteps) * Math.PI * 2;
          const p = project(u, v);
          if (j === 0) ctx.moveTo(p.x, p.y);
          else ctx.lineTo(p.x, p.y);
        }
        ctx.strokeStyle = dark ? "rgba(140, 180, 245, 0.36)" : "rgba(44, 70, 117, 0.34)";
        ctx.stroke();
      }

      for (let j = 0; j < vSteps; j++) {
        const v = (j / vSteps) * Math.PI * 2;
        ctx.beginPath();
        for (let i = 0; i <= uSteps; i++) {
          const u = (i / uSteps) * Math.PI * 2;
          const p = project(u, v);
          if (i === 0) ctx.moveTo(p.x, p.y);
          else ctx.lineTo(p.x, p.y);
        }
        ctx.strokeStyle = dark ? "rgba(223, 161, 103, 0.35)" : "rgba(154, 91, 37, 0.34)";
        ctx.stroke();
      }

      requestAnimationFrame(renderTorus);
    };
    renderTorus();
  }
});
