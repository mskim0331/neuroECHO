// NeuroECHO home-page background: glowing cyan-to-purple wave ribbons.
// The ribbons swell, speed up and spread outward as the cursor (or a finger
// on phones) gets close to the "Start the Test" button.
(function () {
  const canvas = document.getElementById("ne-waves");
  if (!canvas || canvas.dataset.running) return;
  canvas.dataset.running = "1";

  const ctx = canvas.getContext("2d");
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const COLORS = ["#3CDBF8", "#4F7BF7", "#7B6FF0", "#8B5CF6"];

  // Each ribbon is a bundle of thin strands, like silk.
  // y: resting height (fraction of screen), dir: which way it spreads (-1 up, +1 down)
  const RIBBONS = [
    { y: 0.13, amp: 34, freq: 1.1, speed: 0.30, phase: 0.0, dir: -1, strands: 7, alpha: 0.55 },
    { y: 0.22, amp: 26, freq: 1.6, speed: -0.22, phase: 2.1, dir: -1, strands: 5, alpha: 0.35 },
    { y: 0.80, amp: 40, freq: 0.9, speed: 0.26, phase: 4.0, dir: 1, strands: 8, alpha: 0.6 },
    { y: 0.88, amp: 30, freq: 1.4, speed: -0.34, phase: 1.3, dir: 1, strands: 6, alpha: 0.45 },
    { y: 0.72, amp: 22, freq: 2.0, speed: 0.18, phase: 5.2, dir: 1, strands: 4, alpha: 0.25 },
  ];

  let W = 0, H = 0, left = 0;
  let mouseX = -1e4, mouseY = -1e4;
  let energy = 0;      // 0 = calm, 1 = cursor on the Start button
  let frameCount = 0;
  let t = 0, last = performance.now();

  // Cover only the main page area, not the sidebar
  function fit() {
    const main = canvas.closest('[data-testid="stMain"]');
    const r = main ? main.getBoundingClientRect() : { left: 0, width: window.innerWidth };
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (r.left === left && r.width === W && window.innerHeight === H) return;
    left = r.left; W = r.width; H = window.innerHeight;
    canvas.style.left = left + "px";
    canvas.style.width = W + "px";
    canvas.style.height = H + "px";
    canvas.width = Math.round(W * dpr);
    canvas.height = Math.round(H * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  function onPointer(e) {
    const p = e.touches ? e.touches[0] : e;
    if (!p) return;
    mouseX = p.clientX;
    mouseY = p.clientY;
  }
  window.addEventListener("mousemove", onPointer, { passive: true });
  window.addEventListener("touchstart", onPointer, { passive: true });
  window.addEventListener("touchmove", onPointer, { passive: true });

  function startButton() {
    return document.querySelector(".st-key-start_test button");
  }

  // How close is the pointer to the Start button? 1 = on it, 0 = far away
  function proximity(btn) {
    if (!btn) return 0;
    const r = btn.getBoundingClientRect();
    const dx = Math.max(r.left - mouseX, 0, mouseX - r.right);
    const dy = Math.max(r.top - mouseY, 0, mouseY - r.bottom);
    const d = Math.hypot(dx, dy);
    const k = Math.max(0, 1 - d / 320);
    return k * k * (3 - 2 * k); // smoothstep
  }

  function draw() {
    ctx.clearRect(0, 0, W, H);
    ctx.globalCompositeOperation = "lighter";
    const grad = ctx.createLinearGradient(0, 0, W, 0);
    COLORS.forEach((c, i) => grad.addColorStop(i / (COLORS.length - 1), c));
    const mx = mouseX - left;

    for (const rb of RIBBONS) {
      const spread = rb.dir * energy * H * 0.09;            // push outward
      const amp = rb.amp * (1 + 1.7 * energy);              // swell
      for (let s = 0; s < rb.strands; s++) {
        const off = (s - rb.strands / 2) * (3 + 5 * energy); // strands fan out
        const ph = rb.phase + s * 0.18;
        ctx.beginPath();
        for (let x = -20; x <= W + 20; x += 8) {
          const u = (x / Math.max(W, 1)) * Math.PI * 2 * rb.freq;
          // a gentle bulge right under the cursor
          const near = Math.exp(-Math.pow((x - mx) / 220, 2)) * 0.5;
          const y =
            rb.y * H + spread + off +
            amp * (1 + near) *
              (Math.sin(u + t * rb.speed * 2 + ph) +
               0.45 * Math.sin(1.7 * u - t * rb.speed * 1.3 + ph * 1.5));
          if (x === -20) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        const centre = 1 - Math.abs(s - rb.strands / 2) / (rb.strands / 2 + 1);
        ctx.strokeStyle = grad;
        ctx.globalAlpha = rb.alpha * (0.35 + 0.65 * centre) * (0.75 + 0.5 * energy);
        ctx.lineWidth = s === Math.floor(rb.strands / 2) ? 2.2 : 1;
        ctx.shadowColor = "rgba(123, 111, 240, 0.9)";
        ctx.shadowBlur = s === Math.floor(rb.strands / 2) ? 14 + 18 * energy : 0;
        ctx.stroke();
      }
    }
    ctx.globalAlpha = 1;
    ctx.shadowBlur = 0;
  }

  function cleanup() {
    window.removeEventListener("mousemove", onPointer);
    window.removeEventListener("touchstart", onPointer);
    window.removeEventListener("touchmove", onPointer);
  }

  function frame(now) {
    // Stop when the user leaves the home page (Streamlit removes the canvas)
    if (!canvas.isConnected) return cleanup();
    if (frameCount++ % 20 === 0) fit();

    const btn = startButton();
    const target = proximity(btn);
    energy += (target - energy) * 0.07;

    const dt = Math.min((now - last) / 1000, 0.05);
    last = now;
    t += dt * (1 + 1.8 * energy);                            // speed up near the button

    if (btn) {
      btn.style.boxShadow =
        "0 0 " + (8 + 40 * energy) + "px rgba(139, 92, 246, " + (0.25 + 0.6 * energy) + ")";
    }
    draw();
    requestAnimationFrame(frame);
  }

  fit();
  if (reduceMotion) {
    draw(); // still picture, no motion
  } else {
    requestAnimationFrame(frame);
  }
})();
