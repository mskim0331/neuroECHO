# CLAUDE.md

Streamlit app (`app.py`) for a science fair project: screens speech recordings for HC / MCI+ / MCI- using eGeMAPSv02 acoustic features and a trained scikit-learn model (`mci_acoustic_model.joblib`).

## Rule: only change UI/styling

You may change **only** UI and styling: page layout, titles, text, markdown, emojis, colors, CSS, column arrangement, widget labels, chart appearance (colors, sizes, fonts, titles, axis labels), captions, and expanders.

**Never change** the model loading, feature extraction, or prediction logic. In `app.py` that means:

- **Model loading:** `load_model_bundle()`, the `joblib.load(...)` call, the model filename, and unpacking `pipeline`, `feature_cols`, `classes`, `selected_feats_by_task` from the bundle.
- **Feature extraction:** `load_smile_extractor()` (feature set and feature level), `extract_task_features()`, and the order of tasks (`CTD`, `PFT`, `SFT`) when features are collected.
- **Prediction:** building `x_row`, `pipeline.predict_proba(...)`, `argmax` / `pred_group`, the demo preset values (built from the model weights, `means + 0.75 * direction * stds`, so Sample A predicts HC and Sample B predicts MCI+), and the XAI contribution math (`z_scores * weights`).

Also do not modify `mci_acoustic_model.joblib` or the pinned versions in `requirements.txt` (`scikit-learn==1.6.1` must match the saved model).

If a UI change seems to need a change to any of the above, stop and ask first.
