import base64
import os
import tempfile
import joblib
import numpy as np
import opensmile
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import feature_info

# Theme colors (keep in sync with .streamlit/config.toml)
THEME_CYAN = "#3CDBF8"    # left side of the logo's brain gradient
THEME_VIOLET = "#7B6FF0"  # middle of the gradient (primaryColor)
THEME_PURPLE = "#8B5CF6"  # right side of the gradient
THEME_TEXT = "#E6E9F2"
THEME_FONT = "Helvetica Neue, Helvetica, Arial, sans-serif"
BRAND_FONT = "'Exo 2 NE', 'Exo 2', sans-serif"  # served from static/fonts

# 1. Page Configuration
st.set_page_config(
    page_title="NeuroECHO",
    page_icon="logo.png" if os.path.exists("logo.png") else None,
    layout="wide",
)


def logo_data_uri():
  if not os.path.exists("logo.png"):
    return None
  with open("logo.png", "rb") as f:
    return "data:image/png;base64," + base64.b64encode(f.read()).decode()


def wordmark_html(font_size):
  """'Neuro' thin + 'ECHO' heavy, in the logo's gradient (matches the banner)."""
  return (
      f'<span class="ne-word" style="font-size:{font_size};">'
      '<span class="ne-neuro">Neuro</span><span class="ne-echo">ECHO</span>'
      "</span>"
  )


# Brand header: logo + "NeuroECHO" in the top-left (top of the sidebar).
# Clicking it goes back to the home page and starts over.
def render_brand_header():
  uri = logo_data_uri()
  logo_html = (
      f'<img class="ne-brand-logo" src="{uri}" alt="NeuroECHO logo" style="height:58px;">'
      if uri
      else ""
  )
  st.sidebar.markdown(
      f"""
      <a class="ne-brand" href="./" target="_self" title="Back to home"
         style="display:flex; align-items:center; gap:8px; margin-bottom:8px;
                text-decoration:none; white-space:nowrap;">
        {logo_html}
        {wordmark_html("27px")}
      </a>
      """,
      unsafe_allow_html=True,
  )


render_brand_header()

# Give primary buttons the logo's cyan-to-purple gradient
st.markdown(
    f"""
    <style>
    .stButton > button[kind="primary"] {{
      background: linear-gradient(90deg, {THEME_CYAN}, {THEME_PURPLE});
      color: #000000;
      font-weight: 700;
      border: none;
    }}
    .stButton > button[kind="primary"]:hover {{
      filter: brightness(1.12);
      color: #000000;
    }}
    .stButton > button[kind="primary"]:disabled {{
      background: #2A2A35;
      color: #77798A;
    }}

    /* Brand header acts like a button: gentle "breathing" glow,
       expands with a brighter glow on hover, presses in on click */
    .ne-brand {{ cursor: pointer; position: relative; }}
    .ne-brand::before {{  /* soft round glow behind the logo */
      content: ""; position: absolute; left: -6px; top: 50%;
      width: 110px; height: 80px; transform: translateY(-50%) scale(0.6);
      background: radial-gradient(closest-side, rgba(60,219,248,0.45),
                  rgba(139,92,246,0.25) 60%, transparent);
      filter: blur(6px); opacity: 0; pointer-events: none;
      transition: opacity 0.35s ease, transform 0.45s cubic-bezier(.34,1.56,.64,1);
    }}
    .ne-brand:hover::before {{ opacity: 1; transform: translateY(-50%) scale(1.15); }}
    .ne-brand .ne-brand-logo {{
      position: relative;
      mix-blend-mode: screen;  /* black logo background blends into the glow */
      transform-origin: left center;
      transition: transform 0.35s cubic-bezier(.34,1.56,.64,1), filter 0.35s ease;
      animation: ne-breathe 3.2s ease-in-out infinite;
    }}
    .ne-brand .ne-word {{
      display: inline-block;
      transition: transform 0.35s cubic-bezier(.34,1.56,.64,1), letter-spacing 0.35s ease;
      transform-origin: left center;
    }}
    .ne-brand:hover .ne-brand-logo {{
      transform: scale(1.15);
      animation: none;
      filter: brightness(1.3) saturate(1.3);
    }}
    .ne-brand:hover .ne-word {{ transform: translateX(8px) scale(1.04); letter-spacing: 0.02em; }}
    .ne-brand:active .ne-brand-logo {{ transform: scale(1.05); transition-duration: 0.1s; }}
    @keyframes ne-breathe {{
      0%, 100% {{ filter: brightness(1); transform: scale(1); }}
      50% {{ filter: brightness(1.25); transform: scale(1.03); }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .ne-brand .ne-brand-logo {{ animation: none; }}
    }}
    /* Brand font (Exo 2, SIL Open Font License, see static/fonts/OFL.txt) */
    @font-face {{
      font-family: 'Exo 2 NE';
      src: url('/app/static/fonts/Exo2-Variable.ttf') format('truetype');
      font-weight: 100 900;
      font-display: swap;
    }}
    .ne-word {{
      font-family: {BRAND_FONT};
      line-height: 1.1;
      letter-spacing: 0.01em;
      filter: drop-shadow(0 0 10px rgba(123, 111, 240, 0.45));
    }}
    .ne-neuro, .ne-echo {{
      -webkit-background-clip: text;
      background-clip: text;
      color: transparent;
    }}
    .ne-neuro {{
      font-weight: 200;
      background-image: linear-gradient(90deg, #F2F0FF, #B8C4FF);
    }}
    .ne-echo {{
      font-weight: 800;
      background-image: linear-gradient(90deg, #9DB8FF, #A86BFF 55%, {THEME_PURPLE});
    }}

    /* Page content sits above the animated waves */
    .block-container {{
      position: relative;
      z-index: 1;
    }}
    #ne-waves {{
      position: fixed;
      top: 0;
      z-index: -1;
      pointer-events: none;
    }}
    /* 3D tilt on buttons (driven by static/tilt.js) */
    .stButton > button,
    [data-testid="stFileUploaderDropzone"] button {{
      position: relative;
      overflow: hidden;
      transform-style: preserve-3d;
      will-change: transform;
      transition: transform 0.25s ease-out, box-shadow 0.25s ease,
                  filter 0.2s ease, background-color 0.2s ease;
    }}
    .stButton > button.ne-tilting,
    [data-testid="stFileUploaderDropzone"] button.ne-tilting {{
      transition: transform 0.08s linear, box-shadow 0.25s ease;
      box-shadow: 0 12px 28px rgba(123, 111, 240, 0.35);
    }}
    /* soft light that follows the cursor */
    .stButton > button::after,
    [data-testid="stFileUploaderDropzone"] button::after {{
      content: "";
      position: absolute;
      inset: 0;
      border-radius: inherit;
      pointer-events: none;
      opacity: 0;
      transition: opacity 0.25s ease;
      background: radial-gradient(circle at var(--ne-gx, 50%) var(--ne-gy, 50%),
                                  rgba(255, 255, 255, 0.35), transparent 60%);
    }}
    .ne-tilting::after {{
      opacity: 1;
    }}

    /* Clickable feature buttons on the results page */
    [class*="st-key-feature_pills"] button {{
      border-radius: 999px;
      border: 1px solid rgba(123, 111, 240, 0.45);
      background: rgba(18, 18, 26, 0.85);
      transition: transform 0.15s ease, color 0.15s ease,
                  border-color 0.15s ease, box-shadow 0.15s ease;
    }}
    [class*="st-key-feature_pills"] button p {{
      transition: color 0.15s ease;
    }}
    [class*="st-key-feature_pills"] button:hover {{
      transform: scale(1.03);
      border-color: {THEME_CYAN};
      box-shadow: 0 0 14px rgba(60, 219, 248, 0.25);
    }}
    [class*="st-key-feature_pills"] button:hover p {{
      color: {THEME_CYAN};
    }}
    .st-key-feature_pills_top button {{
      justify-content: flex-start;
      text-align: left;
    }}
    .st-key-contrib_chart .nsewdrag {{
      cursor: pointer !important;
    }}
    .st-key-feature_pills_all {{
      display: none !important;
    }}
    /* Clickable feature names on the chart's y-axis */
    .st-key-contrib_chart .ytick text {{
      pointer-events: all !important;
      cursor: pointer;
      transition: fill 0.15s ease, font-size 0.15s ease;
    }}
    .st-key-contrib_chart .ytick text:hover {{
      fill: {THEME_CYAN} !important;
      font-size: 12.8px !important;
    }}

    /* CTD picture: glowing gradient frame that grows a little on hover */
    .ne-picture-wrap {{
      display: flex;
      justify-content: center;
      margin: 1.2rem 0 1.6rem 0;
    }}
    .ne-picture {{
      width: min(760px, 100%);
      padding: 3px;
      border-radius: 18px;
      background: linear-gradient(135deg, {THEME_CYAN}, {THEME_VIOLET}, {THEME_PURPLE});
      box-shadow: 0 0 18px rgba(123, 111, 240, 0.35);
      transition: transform 0.35s ease, box-shadow 0.35s ease;
      transform-origin: center;
    }}
    .ne-picture img {{
      display: block;
      width: 100%;
      height: auto;
      border-radius: 15px;
      background: #FFFFFF;
    }}
    .ne-picture:hover {{
      transform: scale(1.04);
      box-shadow: 0 0 42px rgba(139, 92, 246, 0.7),
                  0 0 90px rgba(60, 219, 248, 0.25);
    }}
    .ne-picture-caption {{
      text-align: center;
      font-size: 0.9rem;
      opacity: 0.7;
      margin-top: 1.2rem;
    }}
    @media (prefers-reduced-motion: reduce) {{
      .ne-picture {{ transition: none; }}
      .ne-picture:hover {{ transform: none; }}
    }}

    .st-key-about_card, .st-key-steps_card {{
      background: rgba(6, 6, 14, 0.62);
      backdrop-filter: blur(6px);
      -webkit-backdrop-filter: blur(6px);
    }}

    /* Line between the sidebar and the main page, in the logo's gradient */
    section[data-testid="stSidebar"] {{
      border-right: 2px solid transparent !important;
      border-image: linear-gradient(180deg, {THEME_CYAN}, {THEME_PURPLE}) 1 !important;
    }}

    /* Keep content a readable width on big screens */
    .block-container {{
      max-width: 1200px;
    }}

    /* Phones: tighter spacing and smaller headings */
    @media (max-width: 640px) {{
      .block-container {{
        padding-left: 1rem;
        padding-right: 1rem;
        padding-top: 3rem;
      }}
      h1 {{
        font-size: 1.8rem !important;
      }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# 2. Load Trained Model & Initialize openSMILE (Cached for speed)
@st.cache_resource
def load_model_bundle():
  return joblib.load("mci_acoustic_model.joblib")


@st.cache_resource
def load_smile_extractor():
  return opensmile.Smile(
      feature_set=opensmile.FeatureSet.eGeMAPSv02,
      feature_level=opensmile.FeatureLevel.Functionals,
  )


try:
  bundle = load_model_bundle()
  pipeline = bundle["pipeline"]
  feature_cols = bundle["feature_cols"]
  classes = bundle["classes"]
  selected_feats_by_task = bundle["selected_feats_by_task"]
except FileNotFoundError:
  st.error(
      "`mci_acoustic_model.joblib` not found! Please place the model file in"
      " the same folder as `app.py`."
  )
  st.stop()

smile = load_smile_extractor()


# Helper function to extract eGeMAPSv02 features from audio bytes
def extract_task_features(audio_bytes, task_name):
  with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
    tmp.write(audio_bytes)
    tmp_path = tmp.name
  try:
    df_feat = smile.process_file(tmp_path)
    req_cols = selected_feats_by_task[task_name]
    return {f"{task_name}_{c}": float(df_feat[c].iloc[0]) for c in req_cols}
  finally:
    if os.path.exists(tmp_path):
      os.remove(tmp_path)


# 3. Sidebar: Demo Mode (shown on every page)
DEMO_NONE = "None (Use Live Audio)"
with st.sidebar:
  st.divider()
  st.header("Quick Demo Mode")
  st.caption(
      "Use synthetic preset values if a microphone is unavailable during"
      " presentation."
  )
  # Keep the choice in its own key: Streamlit can clear widget state when the
  # page changes, so the widget is re-seeded from it on every page.
  st.session_state.setdefault("demo_preset", DEMO_NONE)
  st.session_state["_demo_widget"] = st.session_state["demo_preset"]
  st.selectbox(
      "Load Sample Acoustic Profile:",
      [
          DEMO_NONE,
          "Sample A (Typical HC Profile)",
          "Sample B (Subtle MCI+ Profile)",
      ],
      key="_demo_widget",
      on_change=lambda: st.session_state.update(
          demo_preset=st.session_state["_demo_widget"]
      ),
  )

  # 3D button tilt, loaded on every page (kept in the sidebar so it adds no
  # empty space to the main page)
  with open("static/tilt.js") as f:
    st.html(f"<script>{f.read()}</script>", unsafe_allow_javascript=True)
  with open("static/chart_links.js") as f:
    st.html(f"<script>{f.read()}</script>", unsafe_allow_javascript=True)


def demo_mode_on():
  return st.session_state["demo_preset"] != DEMO_NONE


# Recordings are kept here (not in widget state) so they survive page changes
if "audio" not in st.session_state:
  st.session_state["audio"] = {}


# 4. The linear flow: Home -> CTD -> PFT -> SFT -> Results
TASK_ORDER = ["CTD", "PFT", "SFT"]
TASKS = {
    "CTD": {
        "title": "Picture Description",
        "instructions": (
            "Look at the picture below and **describe everything"
            " you see happening** in it. Keep talking for about **30–60"
            " seconds**."
        ),
    },
    "PFT": {
        "title": "Phonemic Fluency",
        "instructions": (
            "Say as many words as you can that **start with the letter 'P'**"
            " in **60 seconds**. Avoid names of people and places."
        ),
    },
    "SFT": {
        "title": "Semantic Fluency",
        "instructions": (
            "Name as many **animals** as you can in **60 seconds**."
        ),
    },
}
PAGES = {}  # filled in at the bottom of the file


def go_to(name):
  st.switch_page(PAGES[name])


def render_home():
  # Animated wave background (home page only)
  with open("static/waves.js") as f:
    waves_js = f.read()
  st.html(
      f'<canvas id="ne-waves"></canvas><script>{waves_js}</script>',
      unsafe_allow_javascript=True,
  )

  uri = logo_data_uri()
  logo_html = (
      f'<img src="{uri}" alt="NeuroECHO logo"'
      ' style="width:clamp(130px, 22vw, 240px); mix-blend-mode:screen;">'
      if uri
      else ""
  )
  st.markdown(
      f"""
      <div style="display:flex; flex-wrap:wrap; justify-content:center;
                  align-items:center; gap:0.5rem 1.2rem; margin-top:2.5rem;">
        {logo_html}
        {wordmark_html("clamp(2.8rem, 7.5vw, 5.2rem)")}
      </div>
      <div style="display:flex; align-items:center; justify-content:center;
                  gap:1rem; margin:1rem auto 2.5rem auto; max-width:900px;">
        <span style="flex:1; height:1px; background:linear-gradient(90deg,
                     transparent, {THEME_CYAN});"></span>
        <span style="letter-spacing:0.28em; font-family:{BRAND_FONT};
                     font-weight:300; font-size:clamp(0.75rem, 1.8vw, 1.05rem);
                     color:{THEME_TEXT}; text-align:center;">
          Early Cognitive Health from Oral acoustics
        </span>
        <span style="flex:1; height:1px; background:linear-gradient(90deg,
                     {THEME_PURPLE}, transparent);"></span>
      </div>
      """,
      unsafe_allow_html=True,
  )

  # Side by side on a computer, stacked on a phone
  about_col, steps_col = st.columns(2, gap="medium")
  with about_col:
    with st.container(border=True, height="stretch", key="about_card"):
      st.markdown("#### What is NeuroECHO?")
      st.markdown(
          "NeuroECHO listens to **how** you speak rather than **what** you"
          " say. It measures subtle acoustic biomarkers (eGeMAPSv02) across"
          " three short speech tasks to screen for **HC**, **MCI+**, and"
          " **MCI-**, targeting early-stage cases (`MCI+`) that often pass"
          " linguistic assessments."
      )
  with steps_col:
    with st.container(border=True, height="stretch", key="steps_card"):
      st.markdown("#### How it works")
      st.markdown(
          "1. **Picture Description (CTD)**: describe a picture\n"
          "2. **Phonemic Fluency (PFT)**: words starting with 'P'\n"
          "3. **Semantic Fluency (SFT)**: name animals\n"
          "4. **Results**: see your screening result and what drove it"
      )

  st.write("")
  _, button_col, _ = st.columns([1, 2, 1])
  with button_col:
    if st.button(
        "Start the Test →",
        type="primary",
        use_container_width=True,
        key="start_test",
    ):
      st.session_state["audio"] = {}
      go_to("CTD")
  st.markdown(
      '<p style="text-align:center; font-size:0.85rem; opacity:0.6;">'
      "Disclaimer: This tool is an academic research prototype developed for"
      " KSEF 2026 and is not a clinical diagnostic device.</p>",
      unsafe_allow_html=True,
  )


def render_task(task_key):
  step = TASK_ORDER.index(task_key) + 1
  task = TASKS[task_key]

  st.progress(step / 4, text=f"Step {step} of 3")
  st.title(f"Task {step}: {task['title']} ({task_key})")
  st.markdown(task["instructions"])

  if task_key == "CTD":
    st.markdown(
        """
        <div class="ne-picture-wrap">
          <div style="width:min(760px, 100%);">
            <div class="ne-picture">
              <img src="/app/static/ctd_picture.jpg"
                   alt="Picture to describe: a kitchen scene">
            </div>
            <div class="ne-picture-caption">
              Describe everything you see happening in this picture.
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

  if demo_mode_on():
    st.info(
        "Demo mode is on, so no recording is needed. Press **Next** to"
        " continue."
    )

  input_mode = st.radio(
      "Select Input Method:",
      ["Live Microphone Recording", "Upload WAV File"],
      horizontal=True,
      key=f"mode_{task_key}",
  )
  if input_mode == "Live Microphone Recording":
    audio = st.audio_input(f"Record {task_key}", key=f"rec_{task_key}")
  else:
    audio = st.file_uploader(
        f"Upload {task_key} (.wav)", type=["wav"], key=f"up_{task_key}"
    )

  if audio is not None:
    st.session_state["audio"][task_key] = audio
  elif task_key in st.session_state["audio"]:
    st.success(
        "Your earlier recording for this task is saved. Record or upload"
        " again to replace it."
    )

  ready = demo_mode_on() or task_key in st.session_state["audio"]
  is_last = step == len(TASK_ORDER)

  st.write("")
  back_col, _, next_col = st.columns([1, 2, 1])
  with back_col:
    if st.button("← Back", use_container_width=True, key=f"back_{task_key}"):
      go_to("home" if step == 1 else TASK_ORDER[step - 2])
  with next_col:
    next_label = "Analyze Acoustic Biomarkers" if is_last else "Next →"
    if st.button(
        next_label,
        type="primary",
        use_container_width=True,
        disabled=not ready,
        key=f"next_{task_key}",
    ):
      go_to("results" if is_last else TASK_ORDER[step])
  if not ready:
    st.caption("Record or upload this task to continue.")


def render_ctd():
  render_task("CTD")


def render_pft():
  render_task("PFT")


def render_sft():
  render_task("SFT")


def request_start_over():
  st.session_state["start_over"] = True
  st.session_state.pop("_last_chart_click", None)


def render_results():
  # Handled before the analysis runs, so "Start a new test" is instant
  if st.session_state.pop("start_over", False):
    st.session_state["audio"] = {}
    go_to("home")

  st.progress(1.0, text="Complete")
  st.title("Your Results")
  render_results_analysis(
      st.session_state.get("demo_preset", DEMO_NONE),
      {k: st.session_state["audio"].get(k) for k in TASK_ORDER},
  )
  st.write("")
  st.button(
      "Start a New Test",
      type="primary",
      use_container_width=True,
      on_click=request_start_over,
  )


@st.dialog("About this feature")
def show_feature_dialog(feature, z, contrib, pred_group):
  info = feature_info.describe(feature)
  st.markdown(f"### {info['label']}")
  st.caption(f"Measured during {info['task_name']}: {info['task_about']}.")
  st.markdown(f"**What it measures**  \n{info['what']}")
  st.markdown(f"**What it can indicate**  \n{info['indicates']}")
  direction = "above" if z > 0 else "below"
  effect = (
      f"pushed the result **toward {pred_group}**"
      if contrib > 0
      else f"pushed the result **away from {pred_group}**"
  )
  st.markdown(
      f"**In this result**  \nThis value was **{abs(z):.2f} standard"
      f" deviations {direction}** the study group's average, which {effect}"
      f" (contribution {contrib:+.2f})."
  )
  st.caption(
      "No single feature can show cognitive impairment on its own. The model"
      " weighs all 12 together. Technical name: "
      f"`{info['raw_name']}`"
  )


def feature_button(feature, label, key):
  return st.button(label, key=key, width="content")


# Fragments: clicking a feature only re-runs this part of the page, so the
# audio analysis is not repeated on every click.
@st.fragment
def render_top_features(contributions, z_by_feature, pred_group):
  top = contributions[contributions > 0].sort_values(ascending=False).head(3)
  st.markdown(f"**Top 3 features behind {pred_group}**")
  with st.container(key="feature_pills_top"):
    for rank, (feat, val) in enumerate(top.items(), start=1):
      label = f"{rank}. {feature_info.short_label(feat)}  (+{val:.2f})"
      if st.button(label, key=f"top_{feat}", use_container_width=True):
        show_feature_dialog(feat, z_by_feature[feat], val, pred_group)
  st.caption("Click a feature to learn more about it.")


@st.fragment
def render_contribution_chart(contributions, z_by_feature, pred_group):
  features = list(contributions.index)
  bar_colors = [THEME_PURPLE if v > 0 else THEME_CYAN for v in contributions.values]
  fig = go.Figure(
      go.Bar(
          x=contributions.values,
          y=[feature_info.short_label(f) for f in features],
          orientation="h",
          marker_color=bar_colors,
          selected=dict(marker=dict(opacity=1)),
          unselected=dict(marker=dict(opacity=1)),  # don't dim after a click
          hovertemplate=(
              "%{y}<br>Contribution: %{x:.3f}"
              "<br><i>Click to learn more</i><extra></extra>"
          ),
      )
  )
  fig.add_vline(x=0, line_color=THEME_TEXT, line_width=1)
  fig.update_layout(
      title=f"Feature Contribution Breakdown for '{pred_group}'",
      xaxis_title="Log-Odds Contribution (Purple = Pushes Toward Prediction)",
      font=dict(family=THEME_FONT, color=THEME_TEXT),
      paper_bgcolor="rgba(0,0,0,0)",
      plot_bgcolor="rgba(0,0,0,0)",
      height=460,
      margin=dict(l=10, r=10, t=50, b=10),
      showlegend=False,
      dragmode=False,
      hoverlabel=dict(bgcolor="#12121A", bordercolor=THEME_VIOLET),
  )
  fig.update_xaxes(
      gridcolor="rgba(230,233,242,0.12)", zeroline=False, fixedrange=True
  )
  fig.update_yaxes(fixedrange=True)
  event = st.plotly_chart(
      fig,
      use_container_width=True,
      key="contrib_chart",
      on_select="rerun",
      selection_mode="points",
      config={"displayModeBar": False},
  )

  # A bar was clicked: open its explanation (once per click)
  points = event.selection.points if event else []
  clicked = None
  if points:
    idx = points[0].get("point_index", points[0].get("point_number"))
    if idx is not None:
      clicked = features[int(idx)]
  if clicked != st.session_state.get("_last_chart_click"):
    st.session_state["_last_chart_click"] = clicked
    if clicked:
      show_feature_dialog(
          clicked, z_by_feature[clicked], contributions[clicked], pred_group
      )

  st.caption("Click a feature name to learn more about it.")
  # Hidden: one button per feature. Clicking a y-axis label on the chart
  # presses the matching button (static/chart_links.js).
  with st.container(key="feature_pills_all"):
    for feat in features:
      if feature_button(feat, feature_info.short_label(feat), key=f"pill_{feat}"):
        show_feature_dialog(
            feat, z_by_feature[feat], contributions[feat], pred_group
        )


# 5. Run Inference & Explainable AI (XAI)
def render_results_analysis(demo_preset, audio_inputs):
  user_features = {}

  # Case A: Demo Preset selected
  if demo_preset != "None (Use Live Audio)":
    scaler = pipeline.named_steps["standardscaler"]
    means = scaler.mean_
    stds = scaler.scale_
    # Synthetic profile built from the model's own weights: start at the
    # cohort average and move each feature (by at most 0.75 SD) in the
    # direction the model associates with the chosen group vs. the other two.
    # Result: Sample A -> HC (~82%), Sample B -> MCI+ (~78%).
    target_group = "HC" if "HC" in demo_preset else "MCI+"
    class_weights = pipeline.named_steps["logisticregression"].coef_
    k = list(classes).index(target_group)
    direction = class_weights[k] - np.delete(class_weights, k, axis=0).mean(axis=0)
    direction = direction / np.abs(direction).max()
    sample_vals = means + 0.75 * direction * stds
    user_features = dict(zip(feature_cols, sample_vals))
    st.info(f"Running analysis using **{demo_preset}**.")

  # Case B: Real Audio Recordings / Uploads
  else:
    missing = [k for k, v in audio_inputs.items() if v is None]
    if missing:
      st.warning(
          f"Please provide audio for all three tasks. Missing: **{', '.join(missing)}**"
      )
      st.stop()

    with st.spinner(
        "Extracting eGeMAPSv02 acoustic features via openSMILE..."
    ):
      for task_key in ["CTD", "PFT", "SFT"]:
        raw_bytes = audio_inputs[task_key].getvalue()
        extracted = extract_task_features(raw_bytes, task_key)
        user_features.update(extracted)

  # Predict probabilities
  x_row = np.array([[user_features[c] for c in feature_cols]])
  probs = pipeline.predict_proba(x_row)[0]
  pred_idx = int(np.argmax(probs))
  pred_group = classes[pred_idx]

  # Explainable AI (XAI) Feature Contributions
  trained_scaler = pipeline.named_steps["standardscaler"]
  trained_clf = pipeline.named_steps["logisticregression"]

  z_scores = trained_scaler.transform(x_row)[0]
  weights = trained_clf.coef_[pred_idx]
  contributions = pd.Series(z_scores * weights, index=feature_cols).sort_values()

  z_by_feature = dict(zip(feature_cols, z_scores))

  # Display Results: cohort + probabilities | top 3 features
  st.subheader("Screening Result & Probabilities")
  res_col1, res_col2 = st.columns(2, gap="large")

  with res_col1:
    with st.container(border=True, height="stretch"):
      st.metric(label="Predicted Cohort", value=pred_group)
      for cls_name, p in zip(classes, probs):
        st.progress(float(p), text=f"{cls_name}: {p * 100:.1f}%")

  with res_col2:
    with st.container(border=True, height="stretch"):
      render_top_features(contributions, z_by_feature, pred_group)

  # Full-width contribution chart below
  st.markdown(
      f"**Explainable AI (XAI): Why did the model predict `{pred_group}`?**"
  )
  render_contribution_chart(contributions, z_by_feature, pred_group)

  with st.expander("View Extracted 12 Acoustic Biomarker Values"):
    df_display = pd.DataFrame(
        {
            "Acoustic Feature": feature_cols,
            "Raw Value": [round(user_features[c], 4) for c in feature_cols],
            "Z-Score (vs. Cohort Mean)": np.round(z_scores, 2),
        }
    )
    st.dataframe(df_display, use_container_width=True, hide_index=True)

  st.caption(
      "Disclaimer: This tool is an academic research prototype developed for"
      " KSEF 2026 and is not a clinical diagnostic device."
  )


# 6. Navigation (hidden menu: users follow the steps in order)
PAGES["home"] = st.Page(render_home, title="Home", default=True)
PAGES["CTD"] = st.Page(render_ctd, title="Picture Description", url_path="ctd")
PAGES["PFT"] = st.Page(render_pft, title="Phonemic Fluency", url_path="pft")
PAGES["SFT"] = st.Page(render_sft, title="Semantic Fluency", url_path="sft")
PAGES["results"] = st.Page(render_results, title="Results", url_path="results")

st.navigation(list(PAGES.values()), position="hidden").run()
