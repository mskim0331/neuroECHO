// NeuroECHO: 3D tilt on buttons. The button leans toward the mouse and a soft
// light follows the cursor. Off on touch screens and for reduced motion.
(function () {
  if (window.__neTilt) return; // install once per browser tab
  window.__neTilt = true;
  if (!window.matchMedia("(hover: hover) and (pointer: fine)").matches) return;
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  const SELECTOR =
    '.stButton > button, [data-testid="stFileUploaderDropzone"] button';
  const MAX_X = 14; // degrees, tilting forward/back
  let active = null;

  function reset(btn) {
    btn.classList.remove("ne-tilting");
    btn.style.transform = "";
  }

  document.addEventListener(
    "pointermove",
    function (e) {
      const btn = e.target.closest ? e.target.closest(SELECTOR) : null;
      if (active && active !== btn) {
        reset(active);
        active = null;
      }
      if (!btn || btn.disabled) return;
      if (btn.closest('[class*="st-key-feature_pills"]')) return; // own hover style
      active = btn;

      const r = btn.getBoundingClientRect();
      const px = (e.clientX - r.left) / r.width;  // 0 = left edge, 1 = right edge
      const py = (e.clientY - r.top) / r.height;  // 0 = top, 1 = bottom
      // Wide buttons tilt less sideways so they don't swing too far
      const maxY = Math.max(4, Math.min(12, 2400 / r.width));
      const rotY = (px - 0.5) * 2 * maxY;
      const rotX = (0.5 - py) * 2 * MAX_X;
      const persp = Math.max(600, r.width * 2);

      btn.classList.add("ne-tilting");
      btn.style.transform =
        "perspective(" + persp + "px) rotateX(" + rotX.toFixed(2) + "deg) rotateY(" +
        rotY.toFixed(2) + "deg) scale(1.04)";
      btn.style.setProperty("--ne-gx", (px * 100).toFixed(1) + "%");
      btn.style.setProperty("--ne-gy", (py * 100).toFixed(1) + "%");
    },
    { passive: true }
  );

  document.addEventListener("pointerleave", function () {
    if (active) {
      reset(active);
      active = null;
    }
  });
})();
