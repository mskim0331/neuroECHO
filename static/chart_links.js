// NeuroECHO results page: make the feature names on the contribution chart's
// y-axis clickable. A click presses the matching (hidden) Streamlit button,
// which opens the "About this feature" pop-up.
(function () {
  if (window.__neChartLinks) return; // install once per browser tab
  window.__neChartLinks = true;

  document.addEventListener("click", function (e) {
    const tick = e.target.closest
      ? e.target.closest(".st-key-contrib_chart .ytick text")
      : null;
    if (!tick) return;
    const label = (tick.getAttribute("data-unformatted") || tick.textContent).trim();
    const buttons = document.querySelectorAll(".st-key-feature_pills_all button");
    for (const btn of buttons) {
      if (btn.innerText.trim() === label) {
        btn.click();
        break;
      }
    }
  });
})();
